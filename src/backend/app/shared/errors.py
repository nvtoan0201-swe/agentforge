"""AppError and the global exception handlers.

Every error leaves the API in the format of api-conventions.md, Section 4:
{"error": {"code", "message", "details", "traceId"}}.
"""

import logging
from dataclasses import dataclass
from typing import Any

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.shared.logging import get_trace_id

logger = logging.getLogger(__name__)

# Common codes of api-conventions.md, Section 5.1: code -> (HTTP status, default message).
COMMON_ERRORS: dict[str, tuple[int, str]] = {
    "VALIDATION_FAILED": (400, "Some fields are invalid."),
    "UNAUTHENTICATED": (401, "Please sign in to continue."),
    "TOKEN_EXPIRED": (401, "Your session has expired."),
    "FORBIDDEN": (403, "You do not have permission to do this."),
    "NOT_FOUND": (404, "The item was not found."),
    "CONFLICT": (409, "The item was changed by someone else. Please reload."),
    "FILE_TOO_LARGE": (413, "The file is larger than 10 MB."),
    "UNSUPPORTED_FILE_TYPE": (415, "Only PDF, DOCX, TXT and MD files are allowed."),
    "RATE_LIMITED": (429, "Too many requests. Please try again later."),
    "INTERNAL_ERROR": (500, "Something went wrong. Please try again."),
    "AI_PROVIDER_ERROR": (502, "The AI service is not available. Please try again."),
    "AI_PROVIDER_TIMEOUT": (504, "The AI service took too long. Please try again."),
    "AI_KEY_REJECTED": (
        400,
        "Your AI provider rejected the request. Check your key, base URL, model and credit.",
    ),
}

_STATUS_TO_CODE = {
    400: "VALIDATION_FAILED",
    401: "UNAUTHENTICATED",
    403: "FORBIDDEN",
    404: "NOT_FOUND",
    405: "NOT_FOUND",
    409: "CONFLICT",
    413: "FILE_TOO_LARGE",
    415: "UNSUPPORTED_FILE_TYPE",
    429: "RATE_LIMITED",
}


@dataclass(frozen=True)
class ErrorDetail:
    field: str
    issue: str


class AppError(Exception):
    """An error with a stable code from api-conventions.md, Section 5.

    Common codes may omit `status` and `message`; business codes must give both.
    """

    def __init__(
        self,
        code: str,
        status: int | None = None,
        message: str | None = None,
        details: list[ErrorDetail] | None = None,
        headers: dict[str, str] | None = None,
    ) -> None:
        default_status, default_message = COMMON_ERRORS.get(code, (None, None))
        resolved_status = status or default_status
        resolved_message = message or default_message
        if resolved_status is None or resolved_message is None:
            raise ValueError(f"AppError {code} needs an explicit status and message")
        super().__init__(resolved_message)
        self.code = code
        self.status = resolved_status
        self.message = resolved_message
        self.details = details or []
        self.headers = headers


def error_body(code: str, message: str, details: list[ErrorDetail]) -> dict[str, Any]:
    return {
        "error": {
            "code": code,
            "message": message,
            "details": [{"field": d.field, "issue": d.issue} for d in details],
            "traceId": get_trace_id(),
        }
    }


def _error_response(error: AppError) -> JSONResponse:
    return JSONResponse(
        status_code=error.status,
        content=error_body(error.code, error.message, error.details),
        headers=error.headers,
    )


def _field_path(location: tuple[int | str, ...]) -> str:
    """Turn a Pydantic location such as ("body", "skills", 0, "whenToUse") into
    "skills[0].whenToUse"."""
    parts = location[1:] if location and location[0] in ("body", "query", "path") else location
    path = ""
    for part in parts:
        if isinstance(part, int):
            path += f"[{part}]"
        else:
            path += f".{part}" if path else str(part)
    return path or "body"


async def _handle_app_error(_: Request, exc: Exception) -> JSONResponse:
    assert isinstance(exc, AppError)
    return _error_response(exc)


async def _handle_validation_error(_: Request, exc: Exception) -> JSONResponse:
    assert isinstance(exc, RequestValidationError)
    details = [
        ErrorDetail(field=_field_path(tuple(err["loc"])), issue=str(err["msg"]))
        for err in exc.errors()
    ]
    return _error_response(AppError("VALIDATION_FAILED", details=details))


async def _handle_http_exception(_: Request, exc: Exception) -> JSONResponse:
    assert isinstance(exc, StarletteHTTPException)
    code = _STATUS_TO_CODE.get(exc.status_code, "INTERNAL_ERROR")
    headers = dict(exc.headers) if exc.headers else None
    return _error_response(AppError(code, headers=headers))


async def _handle_unexpected_error(_: Request, exc: Exception) -> JSONResponse:
    logger.exception("Unexpected error", exc_info=exc)
    return _error_response(AppError("INTERNAL_ERROR"))


def register_error_handlers(app: FastAPI) -> None:
    app.add_exception_handler(AppError, _handle_app_error)
    app.add_exception_handler(RequestValidationError, _handle_validation_error)
    app.add_exception_handler(StarletteHTTPException, _handle_http_exception)
    app.add_exception_handler(Exception, _handle_unexpected_error)
