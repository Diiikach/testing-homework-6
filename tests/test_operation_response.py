import pytest

from ru.hse.OperationResponse import OperationResponse


@pytest.mark.parametrize("body", [12, 12.5, {"balance": 12.5}])
def test_response_round_trip_with_json_body(body):
    original = OperationResponse(OperationResponse.SUCCEED, body)

    restored = OperationResponse.from_string(original.to_result_string())

    assert restored.code == original.code
    assert restored.body == body


def test_nested_response_round_trip():
    inner = OperationResponse(OperationResponse.NO_MONEY, 12.5)
    outer = OperationResponse(OperationResponse.INCORRECT_RESPONSE, inner)

    restored = OperationResponse.from_string(outer.to_result_string())

    assert restored.code == OperationResponse.INCORRECT_RESPONSE
    assert isinstance(restored.body, OperationResponse)
    assert restored.body.code == OperationResponse.NO_MONEY
    assert restored.body.body == 12.5


def test_malformed_response_is_reported_as_undefined():
    response = OperationResponse.from_string("0|9|unknown")

    assert response.code == OperationResponse.UNDEFINED_ERROR
    assert response.body == "0|9|unknown"


def test_response_with_body_can_be_formatted():
    response = OperationResponse(OperationResponse.CONNECTION_ERROR, "offline")

    assert str(response) == "No connection to server[offline]"
