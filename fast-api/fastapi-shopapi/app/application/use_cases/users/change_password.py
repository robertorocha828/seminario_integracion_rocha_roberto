# app/application/use_cases/users/change_password.py
from app.domain.entities.user import User
from app.domain.exceptions import FieldValidationError, PlainDetailError
from app.domain.repositories.user_repository import UserRepository
from app.domain.services.password_hasher import PasswordHasher


class ChangePasswordUseCase:
    def __init__(self, users: UserRepository, hasher: PasswordHasher) -> None:
        self.users = users
        self.hasher = hasher

    def execute(
        self, usuario: User, current_password: str, new_password: str, new_password2: str
    ) -> str:
        if not self.hasher.verify(current_password, usuario.hashed_password):
            raise FieldValidationError({"current_password": ["Current password is incorrect."]})
        if new_password != new_password2:
            raise FieldValidationError({"new_password2": ["Passwords do not match."]})
        if len(new_password) < 8:
            raise PlainDetailError("Ensure this field has at least 8 characters.")

        usuario.hashed_password = self.hasher.hash(new_password)
        self.users.update(usuario)
        return "Password updated. Please log in again."