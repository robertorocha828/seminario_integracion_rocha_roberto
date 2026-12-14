# app/presentation/api/error_handlers.py
"""Adaptador de Interface: traduce excepciones de dominio a la forma HTTP
exacta que el contrato público expone. Es el único lugar de toda la app que
sabe que "FieldValidationError" se ve como `{"campo": ["mensaje"]}` en HTTP.
"""

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.domain.exceptions import (
    FieldValidationError,
    InvalidTokenError,
    NotFoundError,
    PermissionDeniedError,
    PlainDetailError,
    SimpleError,
    UnauthorizedError,
)


def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(FieldValidationError)
    async def _field_validation(_: Request, exc: FieldValidationError) -> JSONResponse:
        return JSONResponse(status_code=400, content=exc.errors)

    @app.exception_handler(SimpleError)
    async def _simple_error(_: Request, exc: SimpleError) -> JSONResponse:
        return JSONResponse(status_code=400, content={"error": exc.message})

    @app.exception_handler(PlainDetailError)
    async def _plain_detail(_: Request, exc: PlainDetailError) -> JSONResponse:
        return JSONResponse(status_code=exc.status_code, content={"detail": exc.message})

    @app.exception_handler(NotFoundError)
    async def _not_found(_: Request, exc: NotFoundError) -> JSONResponse:
        return JSONResponse(status_code=404, content={"detail": exc.message})

    @app.exception_handler(UnauthorizedError)
    async def _unauthorized(_: Request, exc: UnauthorizedError) -> JSONResponse:
        return JSONResponse(status_code=401, content={"detail": exc.message})

    @app.exception_handler(InvalidTokenError)
    async def _invalid_token(_: Request, exc: InvalidTokenError) -> JSONResponse:
        return JSONResponse(status_code=401, content={"detail": exc.message})

    @app.exception_handler(PermissionDeniedError)
    async def _permission_denied(_: Request, exc: PermissionDeniedError) -> JSONResponse:
        return JSONResponse(status_code=403, content={"detail": exc.message})