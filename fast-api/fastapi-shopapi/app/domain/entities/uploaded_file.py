# app/domain/entities/uploaded_file.py
from dataclasses import dataclass


@dataclass
class UploadedFile:
    """Representación framework-agnóstica de un archivo subido. La capa de
    presentación convierte el `UploadFile` de FastAPI/Starlette a esto antes
    de invocar un caso de uso — el dominio no debe conocer Starlette."""

    filename: str
    content_type: str
    content: bytes