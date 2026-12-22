# app/infrastructure/persistence/token_blacklist_repository_impl.py
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.domain.repositories.token_blacklist_repository_mp import TokenBlacklistRepository
from app.infrastructure.db.models import BlacklistedTokenModel


class SqlAlchemyTokenBlacklistRepositoryMP(TokenBlacklistRepository):
    def __init__(self, db: Session) -> None:
        self.db = db

    def add(self, jti: str) -> None:
        self.db.add(BlacklistedTokenModel(jti=jti))
        self.db.commit()

    def exists(self, jti: str) -> bool:
        return (
            self.db.scalar(select(BlacklistedTokenModel.id).where(BlacklistedTokenModel.jti == jti))
            is not None
        )
