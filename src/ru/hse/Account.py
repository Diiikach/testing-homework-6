from typing import Optional

from ru.hse.IAccountDataSource import IAccountDataSource
from ru.hse.OperationResponse import OperationResponse


class Account:
    def __init__(self, login: str):
        self.login = login
        self.storage: Optional[IAccountDataSource] = None
        self.active_session: Optional[int] = None

    def get_login(self) -> str:
        return self.login

    def get_active_session(self) -> Optional[int]:
        return self.active_session

    @staticmethod
    def _checked_response(
        response: OperationResponse,
        status_codes: tuple[int, ...],
        balance_codes: tuple[int, ...],
    ) -> OperationResponse:
        if response.code in status_codes:
            return OperationResponse(response.code)
        if response.code == OperationResponse.UNDEFINED_ERROR:
            return response
        if response.code in balance_codes and isinstance(response.body, float):
            return OperationResponse(response.code, response.body)
        return OperationResponse(OperationResponse.INCORRECT_RESPONSE, response)

    def withdraw(self, amount: float) -> OperationResponse:
        if self.storage is None:
            return OperationResponse(OperationResponse.CONNECTION_ERROR)
        if self.active_session is None:
            return OperationResponse(OperationResponse.NOT_LOGGED)

        response = self.storage.withdraw(self.login, self.active_session, amount)
        return self._checked_response(
            response,
            (
                OperationResponse.CONNECTION_ERROR,
                OperationResponse.INCORRECT_SESSION,
                OperationResponse.NOT_LOGGED,
            ),
            (OperationResponse.NO_MONEY, OperationResponse.SUCCEED),
        )

    def deposit(self, amount: float) -> OperationResponse:
        if self.storage is None:
            return OperationResponse(OperationResponse.CONNECTION_ERROR)
        if self.active_session is None:
            return OperationResponse(OperationResponse.NOT_LOGGED)

        response = self.storage.deposit(self.login, self.active_session, amount)
        return self._checked_response(
            response,
            (OperationResponse.CONNECTION_ERROR, OperationResponse.NOT_LOGGED),
            (OperationResponse.SUCCEED,),
        )

    def get_balance(self) -> OperationResponse:
        if self.storage is None:
            return OperationResponse(OperationResponse.CONNECTION_ERROR)
        if self.active_session is None:
            return OperationResponse(OperationResponse.NOT_LOGGED)

        response = self.storage.get_balance(self.login, self.active_session)
        return self._checked_response(
            response,
            (
                OperationResponse.CONNECTION_ERROR,
                OperationResponse.NOT_LOGGED,
                OperationResponse.INCORRECT_SESSION,
            ),
            (OperationResponse.SUCCEED,),
        )

    def init_data_storage(self, accounts_data: IAccountDataSource) -> None:
        self.storage = accounts_data
