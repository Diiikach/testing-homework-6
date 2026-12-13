import base64
import json
from io import BytesIO
from typing import Any

from javaobj import load


class OperationResponse:
    SUCCEED = 0
    ALREADY_LOGGED = 1
    NOT_LOGGED = 2
    NO_USER_INCORRECT_PASSWORD = 3
    INCORRECT_RESPONSE = 4
    UNDEFINED_ERROR = 5
    INCORRECT_SESSION = 6
    NO_MONEY = 7
    ENCODING_ERROR = 8
    ALREADY_INITIATED = 9
    NULL_ARGUMENT = 10
    CONNECTION_ERROR = 11

    def __init__(self, code: int, body: Any = None):
        self.code = code
        self.body = body

    def to_result_string(self) -> str:
        result = str(self.code)
        if isinstance(self.body, OperationResponse):
            return result + "|3|" + self.body.to_result_string()
        if isinstance(self.body, str):
            return result + "|1|" + self.body
        if self.body is not None:
            return result + "|2|" + self._response_to_string(self.body)
        return result

    @classmethod
    def from_string(cls, string: str) -> "OperationResponse":
        try:
            parts = string.split("|", 2)
            code = int(parts[0])
            if code < 0:
                raise ValueError("Negative response code")
            if len(parts) == 1:
                return cls(code)
            if len(parts) != 3:
                raise ValueError("Incomplete response")

            body = cls._decode_body(int(parts[1]), parts[2])
            return cls(code, body)
        except (ValueError, RuntimeError):
            return cls(cls.UNDEFINED_ERROR, string)

    @classmethod
    def _decode_body(cls, mode: int, value: str) -> Any:
        if mode == 1:
            return value
        if mode == 2:
            return cls._response_from_string(value)
        if mode == 3:
            return cls.from_string(value)
        raise ValueError("Unknown response mode")

    @classmethod
    def code_to_error_message(cls, code: int) -> str:
        messages = {
            cls.SUCCEED: "SUCCEED",
            cls.ALREADY_LOGGED: "ALREADY LOGGED OR REGISTERED",
            cls.NOT_LOGGED: "NOT LOGGED",
            cls.NO_USER_INCORRECT_PASSWORD: "INCORRECT PASSWORD OR NO SUCH USER",
            cls.INCORRECT_RESPONSE: "INCORRECT RESPONSE",
            cls.UNDEFINED_ERROR: "UNDEFINED ERROR",
            cls.INCORRECT_SESSION: "INCORRECT SESSION NUMBER",
            cls.NO_MONEY: "NOT ENOUGH MONEY ON BALANCE",
            cls.ENCODING_ERROR: "ENCODING CANNOT BE MADE",
            cls.ALREADY_INITIATED: "ACCOUNT WAS ALREADY INITIATED",
            cls.NULL_ARGUMENT: "Null argument is prohibited",
            cls.CONNECTION_ERROR: "No connection to server",
        }
        return messages.get(code, f"CODE_{code}")

    def __str__(self) -> str:
        message = self.code_to_error_message(self.code)
        if self.body is not None:
            message += f"[{self.body}]"
        return message

    @staticmethod
    def _response_to_string(obj: Any) -> str:
        try:
            serialized = json.dumps(obj).encode("utf-8")
            return base64.b64encode(serialized).decode("ascii")
        except (TypeError, ValueError) as exc:
            raise RuntimeError(f"Serialization error: {exc}") from exc

    @staticmethod
    def _response_from_string(string: str) -> Any:
        try:
            data = base64.b64decode(string, validate=True)
            if data.startswith(b"\xac\xed"):
                return load(BytesIO(data)).value
            return json.loads(data)
        except Exception as exc:
            raise RuntimeError(f"Deserialization error: {exc}") from exc
