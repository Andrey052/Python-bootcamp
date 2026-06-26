from flask import Blueprint, jsonify, request

from domain.service.auth_service import AuthService
from web.model.jwt_request import JwtRequest
from web.model.refresh_jwt_request import RefreshJwtRequest
from web.model.sign_up_request import SignUpRequest


def _jwt_response_to_dict(jwt_response):
    return {
        "type": jwt_response.type,
        "accessToken": jwt_response.accessToken,
        "refreshToken": jwt_response.refreshToken,
    }


def create_auth_controller(auth_service: AuthService) -> Blueprint:
    bp = Blueprint("auth_controller", __name__)

    @bp.route("/sign-up", methods=["POST"])
    def sign_up():
        data = request.get_json(silent=True) or {}

        login = data.get("login")
        password = data.get("password")

        if not login or not password:
            return jsonify({"error": "login and password are required"}), 400

        ok = auth_service.sign_up(SignUpRequest(login=login, password=password))

        if not ok:
            return jsonify({"error": "User already exists or data is invalid"}), 409

        return jsonify({"success": True}), 201

    @bp.route("/sign-in", methods=["POST"])
    def sign_in():
        data = request.get_json(silent=True) or {}

        login = data.get("login")
        password = data.get("password")

        if not login or not password:
            return jsonify({"error": "login and password are required"}), 400

        jwt_response = auth_service.authorize(
            JwtRequest(login=login, password=password)
        )

        if jwt_response is None:
            return jsonify({"error": "Unauthorized"}), 401

        return jsonify(_jwt_response_to_dict(jwt_response)), 200

    @bp.route("/refresh/access", methods=["POST"])
    def refresh_access():
        data = request.get_json(silent=True) or {}

        refresh_token = data.get("refreshToken")

        if not refresh_token:
            return jsonify({"error": "refreshToken is required"}), 400

        refresh_request = RefreshJwtRequest(refreshToken=refresh_token)
        jwt_response = auth_service.refresh_access_token(refresh_request.refreshToken)

        if jwt_response is None:
            return jsonify({"error": "Invalid refresh token"}), 401

        return jsonify(_jwt_response_to_dict(jwt_response)), 200

    @bp.route("/refresh", methods=["POST"])
    def refresh_refresh():
        data = request.get_json(silent=True) or {}

        refresh_token = data.get("refreshToken")

        if not refresh_token:
            return jsonify({"error": "refreshToken is required"}), 400

        refresh_request = RefreshJwtRequest(refreshToken=refresh_token)
        jwt_response = auth_service.refresh_refresh_token(refresh_request.refreshToken)

        if jwt_response is None:
            return jsonify({"error": "Invalid refresh token"}), 401

        return jsonify(_jwt_response_to_dict(jwt_response)), 200

    return bp
