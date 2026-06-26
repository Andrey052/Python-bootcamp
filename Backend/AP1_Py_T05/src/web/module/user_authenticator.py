from functools import wraps

from flask import g, jsonify, request
from web.jwt.jwt_provider import JwtProvider


class UserAuthenticator:
    def __init__(self, jwt_provider: JwtProvider):
        self.jwt_provider = jwt_provider

    def require_auth(self, handler):
        @wraps(handler)
        def wrapper(*args, **kwargs):
            authorization = request.headers.get("Authorization")

            if not authorization or not authorization.startswith("Bearer "):
                return jsonify({"error": "Unauthorized"}), 401

            access_token = authorization.split(" ", 1)[1]

            if not self.jwt_provider.validate_access_token(access_token):
                return jsonify({"error": "Invalid access token"}), 401

            g.current_user_id = self.jwt_provider.get_uuid_from_token(access_token)

            return handler(*args, **kwargs)

        return wrapper