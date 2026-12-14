# app/application/use_cases/auth/dtos.py
from dataclasses import dataclass

from app.domain.entities.user import User


@dataclass
class AuthResult:
    user: User
    access: str
    refresh: str