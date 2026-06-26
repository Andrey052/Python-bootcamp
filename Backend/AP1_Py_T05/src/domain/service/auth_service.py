from uuid import UUID

from domain.service.user_service import UserService
from web.jwt.jwt_provider import JwtProvider
from web.model.jwt_request import JwtRequest
from web.model.jwt_response import JwtResponse
from web.model.sign_up_request import SignUpRequest


class AuthService:
    def __init__(self, user_service: UserService, jwt_provider: JwtProvider):
        self.user_service = user_service
        self.jwt_provider = jwt_provider

    def sign_up(self, request: SignUpRequest) -> bool:
        return self.user_service.create_user(request.login, request.password)

    def authorize(self, request: JwtRequest) -> JwtResponse | None:
        user = self.user_service.validate_credentials(request.login, request.password)

        if user is None:
            return None

        return JwtResponse(
            type="Bearer",
            accessToken=self.jwt_provider.generate_access_token(user),
            refreshToken=self.jwt_provider.generate_refresh_token(user),
        )

    def refresh_access_token(self, refresh_token: str) -> JwtResponse | None:
        if not self.jwt_provider.validate_refresh_token(refresh_token):
            return None

        user_id = self.jwt_provider.get_uuid_from_token(refresh_token)
        user = self.user_service.get(user_id)

        if user is None:
            return None

        return JwtResponse(
            type="Bearer",
            accessToken=self.jwt_provider.generate_access_token(user),
            refreshToken=refresh_token,
        )

    def refresh_refresh_token(self, refresh_token: str) -> JwtResponse | None:
        if not self.jwt_provider.validate_refresh_token(refresh_token):
            return None

        user_id = self.jwt_provider.get_uuid_from_token(refresh_token)
        user = self.user_service.get(user_id)

        if user is None:
            return None

        return JwtResponse(
            type="Bearer",
            accessToken=self.jwt_provider.generate_access_token(user),
            refreshToken=self.jwt_provider.generate_refresh_token(user),
        )