# app/infrastructure/config.py
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    database_url: str = "sqlite:///./shopapi.db"

    secret_key: str
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 60
    refresh_token_expire_days: int = 1

    MEDIA_ROOT: Path = Path(__file__).resolve().parent.parent.parent / "media"
    MEDIA_URL: str = "/media"

    FRONTEND_URL: str = "http://localhost:3000"

    email_backend: str = "console"
    smtp_host: str = "smtp.gmail.com"
    smtp_port: int = 587
    smtp_user: str = ""
    smtp_password: str = ""
    smtp_use_tls: bool = True
    email_from: str = "no-reply@admisiones.dev"

    cors_allowed_origins: list[str] = ["http://localhost:3000"]

    debug: bool = False

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")


settings = Settings()