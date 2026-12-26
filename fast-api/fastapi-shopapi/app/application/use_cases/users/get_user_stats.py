# app/application/use_cases/users/get_user_stats.py
from app.domain.repositories.user_repository import UserRepository
from app.domain.value_objects import UserStats


class GetUserStatsUseCase:
    def __init__(self, users: UserRepository) -> None:
        self.users = users

    def execute(self) -> UserStats:
        return self.users.get_stats()