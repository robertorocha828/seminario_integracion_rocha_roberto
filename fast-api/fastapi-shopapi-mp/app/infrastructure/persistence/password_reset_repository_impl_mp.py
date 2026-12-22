# app/infrastructure/persistence/password_reset_repository_impl.py
from datetime import datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.domain.entities.password_reset_token_mp import PasswordResetToken
from app.domain.repositories.password_reset_repository_mp import PasswordResetRepository
from app.infrastructure.db.models import PasswordResetTokenModel
from app.infrastructure.persistence.mappers_mp import password_reset_token_to_entity


class SqlAlchemyPasswordResetRepositoryMP(PasswordResetRepository):
    def __init__(self, db: Session) -> None:
        self.db = db

    def add(self, token: PasswordResetToken) -> PasswordResetToken:
        model = PasswordResetTokenModel(
            user_id=token.user_id,
            token_hash=token.token_hash,
            expires_at=token.expires_at,
        )
        self.db.add(model)
        self.db.commit()
        self.db.refresh(model)
        return password_reset_token_to_entity(model)

    def get_valid(
        self, user_id: int, token_hash: str, now: datetime
    ) -> PasswordResetToken | None:
        model = self.db.scalar(
            select(PasswordResetTokenModel).where(
                PasswordResetTokenModel.user_id == user_id,
                PasswordResetTokenModel.token_hash == token_hash,
                PasswordResetTokenModel.used_at.is_(None),
                PasswordResetTokenModel.expires_at > now,
            )
        )
        return password_reset_token_to_entity(model) if model else None

    def mark_used(self, token: PasswordResetToken) -> None:
        model = self.db.get(PasswordResetTokenModel, token.id)
        assert model is not None
        model.used_at = token.used_at
        self.db.commit()
