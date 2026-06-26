from datasource.repository.game_repository import GameRepository
from datasource.repository.user_repository import UserRepository
from domain.service.auth_service import AuthService
from domain.service.game_service_impl import GameService
from domain.service.user_service import UserService
from web.jwt.jwt_provider import JwtProvider
from web.module.user_authenticator import UserAuthenticator


class Container:
    def __init__(self):
        self.jwt_provider = JwtProvider()

        self.game_repository = GameRepository()
        self.user_repository = UserRepository()

        self.user_service = UserService(self.user_repository)
        self.auth_service = AuthService(self.user_service, self.jwt_provider)
        self.game_service = GameService(self.game_repository)

        self.authenticator = UserAuthenticator(self.jwt_provider)

    def get_game_repository(self):
        return self.game_repository

    def get_user_repository(self):
        return self.user_repository

    def get_user_service(self):
        return self.user_service

    def get_auth_service(self):
        return self.auth_service

    def get_game_service(self):
        return self.game_service

    def get_authenticator(self):
        return self.authenticator