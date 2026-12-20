# app/domain/exceptions.py
"""Excepciones de dominio.

Los casos de uso lanzan estas excepciones para comunicar fallos de reglas de
negocio sin saber nada de HTTP. La capa de presentación (el `exception_handler`
global de FastAPI) las traduce a la forma HTTP exacta que el contrato público
expone — ver `app/presentation/api/error_handlers.py`.

El contrato distingue tres convenciones de error según el caso:

- `FieldValidationError`: errores de validación por campo, estilo DRF
  (``{"username": ["ya existe"]}``).
- `SimpleError`: errores de negocio puntuales (``{"error": "mensaje"}``).
- `PlainDetailError` / `NotFoundError` / `UnauthorizedError` /
  `PermissionDeniedError`: errores "clásicos" de FastAPI, con `detail` como
  texto plano.
"""


class DomainError(Exception):
    """Excepción base de dominio."""


class NotFoundError(DomainError):
    def __init__(self, message: str = "Not found."):
        self.message = message
        super().__init__(message)


class UnauthorizedError(DomainError):
    def __init__(self, message: str = "Could not validate credentials."):
        self.message = message
        super().__init__(message)


class PermissionDeniedError(DomainError):
    def __init__(self, message: str = "You do not have permission to perform this action."):
        self.message = message
        super().__init__(message)


class PlainDetailError(DomainError):
    """Error de negocio expuesto como `HTTPException(detail=...)` de texto plano."""

    def __init__(self, message: str, status_code: int = 400):
        self.message = message
        self.status_code = status_code
        super().__init__(message)


class FieldValidationError(DomainError):
    """Errores de validación por campo, estilo DRF: ``{"campo": ["mensaje"]}``."""

    def __init__(self, errors: dict[str, list[str]]):
        self.errors = errors
        super().__init__(str(errors))


class SimpleError(DomainError):
    """Error de negocio puntual, expuesto como ``{"error": "mensaje"}``."""

    def __init__(self, message: str):
        self.message = message
        super().__init__(message)


class InvalidTokenError(DomainError):
    """Un token JWT no se pudo decodificar o no tiene el `type` esperado."""

    def __init__(self, message: str = "Token is invalid or expired."):
        self.message = message
        super().__init__(message)