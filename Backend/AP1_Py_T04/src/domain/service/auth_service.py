import base64
from uuid import UUID

from domain.service.user_service import UserService
from web.model.sign_up_request import SignUpRequest


class AuthService:
    def __init__(self, user_service: UserService):
        self.user_service = user_service

    def sign_up(self, request: SignUpRequest) -> bool:
        return self.user_service.create_user(request.login, request.password)

    def authorize(self, authorization_header: str | None) -> UUID | None:
        credentials = self.parse_basic_credentials(authorization_header)
        if credentials is None:
            return None
        login, password = credentials
        user = self.user_service.validate_credentials(login, password)
        return user.id if user else None

    @staticmethod
    def parse_basic_credentials(authorization_header: str | None) -> tuple[str, str] | None:
        if not authorization_header or not authorization_header.startswith("Basic "):
            return None
        try:
            encoded = authorization_header.split(" ", 1)[1]
            decoded = base64.b64decode(encoded).decode("utf-8")
            login, password = decoded.split(":", 1)
            return login, password
        except Exception:
            return None
