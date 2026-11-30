"""AppError and exception handlers producing the standard error body (design doc §9.1).

Body shape: {"error": {"code": "...", "message": "...", "details": {...}}}
"""

import logging
from typing import Any, cast

from fastapi import FastAPI, Request
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

logger = logging.getLogger(__name__)

# Codes for errors raised by Starlette itself (unknown route, wrong method, ...).
_HTTP_STATUS_CODES = {
    400: "BAD_REQUEST",
    404: "NOT_FOUND",
    405: "METHOD_NOT_ALLOWED",
}


class AppError(Exception):
    """An expected error that maps directly to an API error response."""

    def __init__(
        self,
        code: str,
        message: str,
        status_code: int = 400,
        details: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(message)
        self.code = code
        self.message = message
        self.status_code = status_code
        self.details = details or {}


def error_response(
    status_code: int, code: str, message: str, details: dict[str, Any] | None = None
) -> JSONResponse:
    body = {"error": {"code": code, "message": message, "details": details or {}}}
    return JSONResponse(status_code=status_code, content=jsonable_encoder(body))


# Starlette types every handler as (Request, Exception), but it only calls a handler
# for the exception class it was registered for in register_error_handlers().
# cast() passes that guarantee on to mypy; it does nothing at runtime.


async def _handle_app_error(_request: Request, exc: Exception) -> JSONResponse:
    err = cast(AppError, exc)
    return error_response(err.status_code, err.code, err.message, err.details)


async def _handle_http_exception(_request: Request, exc: Exception) -> JSONResponse:
    http_exc = cast(StarletteHTTPException, exc)
    code = _HTTP_STATUS_CODES.get(http_exc.status_code, "HTTP_ERROR")
    return error_response(http_exc.status_code, code, str(http_exc.detail))


async def _handle_validation_error(_request: Request, exc: Exception) -> JSONResponse:
    validation_exc = cast(RequestValidationError, exc)
    # Drop "input" so a rejected request body is never echoed back (it may hold a password).
    errors = [{k: v for k, v in err.items() if k != "input"} for err in validation_exc.errors()]
    return error_response(422, "VALIDATION_ERROR", "Request validation failed.", {"errors": errors})


async def _handle_unexpected(_request: Request, exc: Exception) -> JSONResponse:
    # Full traceback goes to the server log only; the client gets a generic message.
    logger.exception("Unhandled exception", exc_info=exc)
    return error_response(500, "INTERNAL_ERROR", "Something went wrong.")


def register_error_handlers(app: FastAPI) -> None:
    app.add_exception_handler(AppError, _handle_app_error)
    app.add_exception_handler(StarletteHTTPException, _handle_http_exception)
    app.add_exception_handler(RequestValidationError, _handle_validation_error)
    app.add_exception_handler(Exception, _handle_unexpected)
