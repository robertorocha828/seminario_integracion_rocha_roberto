# app/infrastructure/persistence/user_repository_impl.py
from __future__ import annotations

from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.domain.entities.user_mp import User
from app.domain.repositories.user_repository_mp import UserFilters, UserRepository
from app.domain.value_objects import Page, UserStats
from app.infrastructure.db.models import UserModel
from app.infrastructure.persistence.mappers_mp import user_to_entity

ORDENAMIENTOS_PERMITIDOS = {"id", "username", "date_joined"}


class SqlAlchemyUserRepositoryMP(UserRepository):
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_by_id(self, user_id: int) -> User | None:
        model = self.db.get(UserModel, user_id)
        return user_to_entity(model) if model else None

    def get_by_username(self, username: str) -> User | None:
        model = self.db.scalar(select(UserModel).where(UserModel.username == username))
        return user_to_entity(model) if model else None

    def get_by_email(self, email: str) -> User | None:
        model = self.db.scalar(select(UserModel).where(UserModel.email == email))
        return user_to_entity(model) if model else None

    def exists_by_username(self, username: str, exclude_id: int | None = None) -> bool:
        stmt = select(UserModel.id).where(UserModel.username == username)
        if exclude_id is not None:
            stmt = stmt.where(UserModel.id != exclude_id)
        return self.db.scalar(stmt) is not None

    def exists_by_email(self, email: str, exclude_id: int | None = None) -> bool:
        stmt = select(UserModel.id).where(UserModel.email == email)
        if exclude_id is not None:
            stmt = stmt.where(UserModel.id != exclude_id)
        return self.db.scalar(stmt) is not None

    def add(self, user: User) -> User:
        model = UserModel(
            username=user.username,
            email=user.email,
            hashed_password=user.hashed_password,
            first_name=user.first_name,
            last_name=user.last_name,
            is_staff=user.is_staff,
            is_active=user.is_active,
            date_joined=user.date_joined,
            avatar=user.avatar,
        )
        self.db.add(model)
        self.db.commit()
        self.db.refresh(model)
        return user_to_entity(model)

    def update(self, user: User) -> User:
        model = self.db.get(UserModel, user.id)
        assert model is not None
        model.username = user.username
        model.email = user.email
        model.hashed_password = user.hashed_password
        model.first_name = user.first_name
        model.last_name = user.last_name
        model.is_staff = user.is_staff
        model.is_active = user.is_active
        model.avatar = user.avatar
        self.db.commit()
        self.db.refresh(model)
        return user_to_entity(model)

    def delete(self, user: User) -> None:
        model = self.db.get(UserModel, user.id)
        if model is not None:
            self.db.delete(model)
            self.db.commit()

    def list(self, filters: UserFilters, page: int, page_size: int) -> Page[User]:
        stmt = select(UserModel)

        if filters.is_staff is not None:
            stmt = stmt.where(UserModel.is_staff == filters.is_staff)
        if filters.is_active is not None:
            stmt = stmt.where(UserModel.is_active == filters.is_active)
        if filters.search:
            patron = f"%{filters.search}%"
            stmt = stmt.where(
                or_(
                    UserModel.username.ilike(patron),
                    UserModel.email.ilike(patron),
                    UserModel.first_name.ilike(patron),
                    UserModel.last_name.ilike(patron),
                )
            )

        orden = filters.ordering if filters.ordering in ORDENAMIENTOS_PERMITIDOS else "id"
        stmt = stmt.order_by(getattr(UserModel, orden))

        total = self.db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
        offset = (page - 1) * page_size
        models = self.db.scalars(stmt.offset(offset).limit(page_size)).all()

        return Page(
            items=[user_to_entity(m) for m in models],
            total=total,
            page=page,
            page_size=page_size,
        )

    def get_stats(self) -> UserStats:
        total = self.db.scalar(select(func.count()).select_from(UserModel)) or 0
        active = (
            self.db.scalar(
                select(func.count()).select_from(UserModel).where(UserModel.is_active.is_(True))
            )
            or 0
        )
        staff = (
            self.db.scalar(
                select(func.count()).select_from(UserModel).where(UserModel.is_staff.is_(True))
            )
            or 0
        )
        return UserStats(total=total, active=active, inactive=total - active, staff=staff)
