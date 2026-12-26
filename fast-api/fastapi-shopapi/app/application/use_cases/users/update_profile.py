# app/application/use_cases/users/update_profile.py
from typing import Any

from app.application.use_cases.users.dtos import UserView
from app.domain.entities.uploaded_file import UploadedFile
from app.domain.entities.user import User
from app.domain.exceptions import FieldValidationError
from app.domain.repositories.order_repository import OrderRepository
from app.domain.repositories.user_repository import UserRepository
from app.domain.services.image_storage import ImageStorage


class UpdateProfileUseCase:
    def __init__(
        self, users: UserRepository, orders: OrderRepository, images: ImageStorage
    ) -> None:
        self.users = users
        self.orders = orders
        self.images = images

    def execute(
        self, usuario: User, changes: dict[str, Any], avatar: UploadedFile | None = None
    ) -> UserView:
        if "email" in changes and self.users.exists_by_email(changes["email"], exclude_id=usuario.id):
            raise FieldValidationError({"email": ["This email is already in use."]})

        for campo, valor in changes.items():
            setattr(usuario, campo, valor)

        if avatar is not None:
            error = self.images.validate(avatar)
            if error:
                raise FieldValidationError({"avatar": [error]})
            usuario.avatar = self.images.save(avatar, subdir=f"avatars/user_{usuario.id}")

        actualizado = self.users.update(usuario)
        return UserView(actualizado, self.orders.count_by_user(actualizado.id))