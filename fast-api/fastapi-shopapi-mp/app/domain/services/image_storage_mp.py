from abc import ABC, abstractmethod

from app.domain.entities.uploaded_file_mp import UploadedFile


class ImageStorage(ABC):
    @abstractmethod
    def validate(self, file: UploadedFile) -> str | None:
        """Devuelve un mensaje de error si el archivo no es válido, o None si lo es."""

    @abstractmethod
    def save(self, file: UploadedFile, subdir: str) -> str:
        """Guarda el archivo y devuelve la ruta relativa dentro de MEDIA_ROOT."""