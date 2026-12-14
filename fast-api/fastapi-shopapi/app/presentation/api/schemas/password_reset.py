# app/presentation/api/schemas/password_reset.py
from pydantic import BaseModel, EmailStr


class PasswordResetRequestIn(BaseModel):
    email: EmailStr


class PasswordResetConfirmIn(BaseModel):
    uid: str
    token: str
    new_password: str
    new_password2: str