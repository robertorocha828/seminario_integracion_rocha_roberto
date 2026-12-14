# app/domain/services/password_reset_tokens.py
"""Reglas puras de generación/validación de tokens de reseteo de contraseña.
Solo usa la librería estándar (base64, hashlib, secrets) — ningún framework
que swapear, por lo que vive como función concreta en el dominio, no como puerto."""

import base64
import hashlib
import secrets
from datetime import datetime, timedelta, timezone

RESET_TOKEN_EXPIRE_HOURS = 24


def encode_uid(user_id: int) -> str:
    raw = str(user_id).encode()
    return base64.urlsafe_b64encode(raw).rstrip(b"=").decode()


def decode_uid(uid: str) -> int | None:
    try:
        padding = "=" * (-len(uid) % 4)
        raw = base64.urlsafe_b64decode(uid + padding)
        return int(raw.decode())
    except (ValueError, UnicodeDecodeError):
        return None


def hash_token(token_plano: str) -> str:
    return hashlib.sha256(token_plano.encode()).hexdigest()


def generate_reset_token() -> tuple[str, str]:
    token_plano = secrets.token_urlsafe(32)
    return token_plano, hash_token(token_plano)


def new_expiry() -> datetime:
    return datetime.now(timezone.utc) + timedelta(hours=RESET_TOKEN_EXPIRE_HOURS)# app/domain/services/password_reset_tokens.py
"""Reglas puras de generación/validación de tokens de reseteo de contraseña.
Solo usa la librería estándar (base64, hashlib, secrets) — ningún framework
que swapear, por lo que vive como función concreta en el dominio, no como puerto."""

import base64
import hashlib
import secrets
from datetime import datetime, timedelta, timezone

RESET_TOKEN_EXPIRE_HOURS = 24


def encode_uid(user_id: int) -> str:
    raw = str(user_id).encode()
    return base64.urlsafe_b64encode(raw).rstrip(b"=").decode()


def decode_uid(uid: str) -> int | None:
    try:
        padding = "=" * (-len(uid) % 4)
        raw = base64.urlsafe_b64decode(uid + padding)
        return int(raw.decode())
    except (ValueError, UnicodeDecodeError):
        return None


def hash_token(token_plano: str) -> str:
    return hashlib.sha256(token_plano.encode()).hexdigest()


def generate_reset_token() -> tuple[str, str]:
    token_plano = secrets.token_urlsafe(32)
    return token_plano, hash_token(token_plano)


def new_expiry() -> datetime:
    return datetime.now(timezone.utc) + timedelta(hours=RESET_TOKEN_EXPIRE_HOURS)