# app/infrastructure/storage/local_image_storage.py
import uuid
from pathlib import Path

from app.domain.entities.uploaded_file import UploadedFile
from app.domain.services.image_storage import ImageStorage
from app.infrastructure.config import settings

ALLOWED_CONTENT_TYPES = {"image/jpeg", "image/png", "image/webp"}
MAX_IMAGE_SIZE = 2 * 1024 * 1024  # 2 MB


class LocalImageStorage(ImageStorage):
    def validate(self, file: UploadedFile) -> str | None:
        if file.content_type not in ALLOWED_CONTENT_TYPES:
            return "Only JPEG, PNG, and WebP images are allowed."
        if len(file.content) > MAX_IMAGE_SIZE:
            return "Image size must not exceed 2 MB."
        return None

    def save(self, file: UploadedFile, subdir: str) -> str:
        ext = Path(file.filename or "").suffix.lower()
        relative_path = f"{subdir}/{uuid.uuid4()}{ext}"

        destination = settings.MEDIA_ROOT / relative_path
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(file.content)

        return relative_path