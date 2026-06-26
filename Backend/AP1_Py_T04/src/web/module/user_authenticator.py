from functools import wraps

from flask import g, jsonify, request
from domain.service.auth_service import AuthService


class UserAuthenticator:
    def __init__(self, auth_service: AuthService):
        self.auth_service = auth_service

    def require_auth(self, handler):
        @wraps(handler)
        def wrapper(*args, **kwargs):
            user_id = self.auth_service.authorize(request.headers.get("Authorization"))
            if user_id is None:
                return jsonify({"error": "Unauthorized"}), 401, {"WWW-Authenticate": "Basic realm=\"TicTacToe\""}
            g.current_user_id = user_id
            return handler(*args, **kwargs)
        return wrapper
