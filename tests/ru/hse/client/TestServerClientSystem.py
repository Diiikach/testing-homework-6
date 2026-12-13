import os
import socket
import time
from pathlib import Path
from random import randint
from shutil import which
from subprocess import PIPE, Popen, TimeoutExpired
from tempfile import TemporaryDirectory

import pytest
import requests

from ru.hse.client.Client import Client


def _wait_server(host: str, port: int, process: Popen, timeout_s: float = 12.0):
    deadline = time.monotonic() + timeout_s
    while time.monotonic() < deadline:
        if process.poll() is not None:
            raise RuntimeError(f"Server exited with code {process.returncode}")
        try:
            with socket.create_connection((host, port), timeout=0.3):
                response = requests.post(
                    f"http://{host}:{port}/register", json={}, timeout=0.3
                )
                if response.status_code != 404:
                    return
        except (OSError, requests.RequestException):
            pass
        time.sleep(0.1)
    raise RuntimeError(f"Server route did not start on {host}:{port} in {timeout_s}s")


class TestServerClientSystem:
    @pytest.fixture(scope="module")
    def server_for_tests(self):
        external_url = os.getenv("SERVER_URL")
        if external_url:
            yield external_url
            return

        server_dir = Path(__file__).resolve().parents[4] / "server"
        jar_path = server_dir / "HomeTask04Java.jar"
        java_executable = which("java")
        if java_executable is None:
            raise RuntimeError("Java executable was not found")
        with socket.socket() as port_socket:
            port_socket.bind(("127.0.0.1", 0))
            port = port_socket.getsockname()[1]

        with TemporaryDirectory() as temp_dir:
            log_path = Path(temp_dir) / "server.log"
            with log_path.open("w") as log:
                process = Popen(
                    [java_executable, "-jar", str(jar_path), str(port)],
                    cwd=temp_dir,
                    stdin=PIPE,
                    stdout=log,
                    stderr=log,
                    text=True,
                )
                try:
                    try:
                        _wait_server("127.0.0.1", port, process)
                    except RuntimeError as exc:
                        log.flush()
                        raise RuntimeError(
                            f"{exc}\n{log_path.read_text()[-2000:]}"
                        ) from exc
                    yield f"http://127.0.0.1:{port}"
                finally:
                    if process.poll() is None and process.stdin is not None:
                        process.stdin.write("stop\n")
                        process.stdin.flush()
                    try:
                        process.wait(timeout=5)
                    except TimeoutExpired:
                        process.terminate()
                        try:
                            process.wait(timeout=3)
                        except TimeoutExpired:
                            process.kill()
                            process.wait(timeout=3)

    @pytest.fixture(autouse=True)
    def client_for_test(self, server_for_tests):
        self.client = Client(server_for_tests, None)

    def test_client_register_success(self):
        login = f"loginRegisterCorrect_{randint(0, 2000)}"
        account = self.client.register(login, "somePassword")

        assert account is not None
        assert account.active_session is not None
        self.client.logout(account)

    def test_client_login_success(self):
        login = f"loginCorrectForRelogin_{randint(0, 2000)}"
        account = self.client.register(login, "somePassword")
        self.client.logout(account)

        account = self.client.login(login, "somePassword")

        assert account is not None
        assert account.active_session is not None
        self.client.logout(account)
