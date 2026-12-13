"""Run the assignment checks in order and save their actual console output."""

import os
import platform
import shlex
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORT_PATH = ROOT / "report" / "static-analysis.md"
BIN = Path(sys.executable).parent
CHECKS = [
    ("Black", ["black", "--check", "--diff", "--workers", "1", "src"]),
    ("Flake8", ["flake8", "src", "--select=E,F,W"]),
    (
        "Flake8 cognitive complexity",
        ["flake8", "src", "--select=CCR001", "--max-cognitive-complexity=7"],
    ),
    ("Pyrefly", ["pyrefly", "check"]),
    ("Vulture: src", ["vulture", "src", "vulture_whitelist.py"]),
    ("Vulture: tests", ["vulture", "tests", "--min-confidence", "80"]),
    ("Bandit", ["bandit", "-r", "src"]),
    ("Pytest", ["pytest", "-q"]),
]


def make_report(results):
    lines = [
        "# Фактический отчёт о проверках",
        "",
        f"Время запуска: {datetime.now(timezone.utc):%Y-%m-%d %H:%M:%S} UTC  ",
        f"Python: {platform.python_version()}  ",
        f"Платформа: {platform.platform()}",
        "",
        "| № | Проверка | Код завершения |",
        "|---:|---|---:|",
    ]
    for number, (name, _, code, _) in enumerate(results, start=1):
        lines.append(f"| {number} | {name} | {code} |")
    lines.append("")
    for number, (name, command, code, output) in enumerate(results, start=1):
        lines.extend(
            [
                f"## {number}. {name}",
                "",
                f"Команда: `{shlex.join(command)}`  ",
                f"Код завершения: **{code}**",
                "",
                "Вывод:",
                "",
            ]
        )
        lines.extend(
            f"    {line}" for line in (output.strip().splitlines() or ["(пусто)"])
        )
        lines.append("")
    return "\n".join(lines) + "\n"


def main():
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    results = []
    for name, command in CHECKS:
        args = [str(BIN / command[0]), *command[1:]]
        print(f"\n=== {name}: {shlex.join(command)} ===", flush=True)
        result = subprocess.run(
            args,
            cwd=ROOT,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            check=False,
        )
        print(result.stdout or "(пусто)", end="\n", flush=True)
        results.append((name, command, result.returncode, result.stdout))
        REPORT_PATH.write_text(make_report(results), encoding="utf-8")
        if result.returncode != 0:
            break

    summary = os.getenv("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as target:
            target.write(REPORT_PATH.read_text(encoding="utf-8"))
    return 0 if all(code == 0 for _, _, code, _ in results) else 1


if __name__ == "__main__":
    sys.exit(main())
