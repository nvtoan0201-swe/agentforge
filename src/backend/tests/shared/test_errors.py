from typing import Annotated

from fastapi import FastAPI, Query
from fastapi.testclient import TestClient
from pydantic import Field

from app.shared.errors import AppError, ErrorDetail, register_error_handlers
from app.shared.logging import TraceIdMiddleware
from app.shared.schemas import CamelModel


class SkillInput(CamelModel):
    when_to_use: str = Field(min_length=1)


class RequestInput(CamelModel):
    budget_cents: int = Field(gt=0)
    skills: list[SkillInput] = Field(default_factory=list)


def _client() -> TestClient:
    app = FastAPI()
    app.add_middleware(TraceIdMiddleware)
    register_error_handlers(app)

    @app.post("/items")
    def create_item(body: RequestInput) -> dict[str, int]:
        return {"budgetCents": body.budget_cents}

    @app.get("/search")
    def search(page: Annotated[int, Query(ge=1)] = 1) -> dict[str, int]:
        return {"page": page}

    @app.get("/business-error")
    def business_error() -> None:
        raise AppError(
            "WALLET_INSUFFICIENT_BALANCE",
            status=409,
            message="Your balance is too low.",
            details=[ErrorDetail("amountCents", "too high")],
        )

    @app.get("/common-error")
    def common_error() -> None:
        raise AppError("FORBIDDEN")

    @app.get("/crash")
    def crash() -> None:
        raise RuntimeError("database password=hunter2 leaked")

    return TestClient(app, raise_server_exceptions=False)


def _assert_error_shape(body: dict[str, object]) -> dict[str, object]:
    assert set(body) == {"error"}
    error = body["error"]
    assert isinstance(error, dict)
    assert set(error) == {"code", "message", "details", "traceId"}
    assert isinstance(error["traceId"], str) and error["traceId"]
    return error


def test_validation_error_lists_camel_case_fields() -> None:
    response = _client().post("/items", json={"budgetCents": 0, "skills": [{"whenToUse": ""}]})

    assert response.status_code == 400
    error = _assert_error_shape(response.json())
    assert error["code"] == "VALIDATION_FAILED"
    assert error["message"] == "Some fields are invalid."
    fields = {detail["field"] for detail in error["details"]}  # type: ignore[attr-defined]
    assert fields == {"budgetCents", "skills[0].whenToUse"}


def test_query_validation_error_uses_parameter_name() -> None:
    response = _client().get("/search", params={"page": 0})

    assert response.status_code == 400
    error = _assert_error_shape(response.json())
    assert error["details"] == [
        {"field": "page", "issue": "Input should be greater than or equal to 1"}
    ]


def test_business_app_error_keeps_code_status_message_and_details() -> None:
    response = _client().get("/business-error")

    assert response.status_code == 409
    error = _assert_error_shape(response.json())
    assert error["code"] == "WALLET_INSUFFICIENT_BALANCE"
    assert error["message"] == "Your balance is too low."
    assert error["details"] == [{"field": "amountCents", "issue": "too high"}]


def test_common_app_error_uses_default_status_and_message() -> None:
    response = _client().get("/common-error")

    assert response.status_code == 403
    error = _assert_error_shape(response.json())
    assert error["message"] == "You do not have permission to do this."


def test_unknown_route_returns_not_found() -> None:
    response = _client().get("/does-not-exist")

    assert response.status_code == 404
    error = _assert_error_shape(response.json())
    assert error["code"] == "NOT_FOUND"
    assert error["traceId"] == response.headers["X-Trace-Id"]


def test_unexpected_exception_returns_internal_error_without_details() -> None:
    response = _client().get("/crash")

    assert response.status_code == 500
    error = _assert_error_shape(response.json())
    assert error["code"] == "INTERNAL_ERROR"
    assert error["message"] == "Something went wrong. Please try again."
    assert "hunter2" not in response.text


def test_business_code_without_status_is_rejected() -> None:
    try:
        AppError("REQUEST_NOT_EDITABLE")
    except ValueError:
        return
    raise AssertionError("AppError accepted a business code without status and message")
