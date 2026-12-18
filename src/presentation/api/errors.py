# src/presentation/api/errors.py
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from src.domain.errors import (
    DomainError,
    ExternalServiceError,
    NotFoundError,
    ValidationError,
)


def domain_error_handler(_request: Request, exc: Exception) -> JSONResponse:
    assert isinstance(exc, DomainError)
    if isinstance(exc, NotFoundError):
        status_code = 404
    elif isinstance(exc, ValidationError):
        status_code = 400
    elif isinstance(exc, ExternalServiceError):
        status_code = 502
    else:
        status_code = 409

    return JSONResponse(
        status_code=status_code,
        content={"detail": {"code": exc.code, "message": exc.message}},
    )


def register_error_handlers(app: FastAPI) -> None:
    app.add_exception_handler(DomainError, domain_error_handler)
