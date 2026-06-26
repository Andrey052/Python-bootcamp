from uuid import UUID

from datasource.repository.user_repository import UserRepository
from domain.model.user_model import User


class UserService:
    def __init__(self, repository: UserRepository):
        self.repository = repository

    def create_user(self, login: str, password: str) -> bool:
        if not login or not password or self.repository.get_by_login(login):
            return False
        self.repository.save(User(login=login, password=password))
        return True

    def validate_credentials(self, login: str, password: str) -> User | None:
        user = self.repository.get_by_login(login)
        if user is None or user.password != password:
            return None
        return user

    def get(self, user_id: UUID) -> User | None:
        return self.repository.get(user_id)
