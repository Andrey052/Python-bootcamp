from uuid import UUID

from flask_jwt_extended import (
    create_access_token,
    create_refresh_token,
    decode_token,
)
from domain.model.user_model import User


class JwtProvider:
    def generate_access_token(self, user: User) -> str:
        return create_access_token(identity=str(user.id))

    def generate_refresh_token(self, user: User) -> str:
        return create_refresh_token(identity=str(user.id))

    def validate_access_token(self, token: str) -> bool:
        try:
            decoded = decode_token(token)
            return decoded.get("type") == "access"
        except Exception:
            return False

    def validate_refresh_token(self, token: str) -> bool:
        try:
            decoded = decode_token(token)
            return decoded.get("type") == "refresh"
        except Exception:
            return False

    def get_uuid_from_token(self, token: str) -> UUID:
        decoded = decode_token(token)
        return UUID(decoded["sub"])
