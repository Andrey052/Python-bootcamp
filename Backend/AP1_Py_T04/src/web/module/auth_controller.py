from flask import Blueprint, jsonify, request

from domain.service.auth_service import AuthService
from web.model.sign_up_request import SignUpRequest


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
        user_id = auth_service.authorize(request.headers.get("Authorization"))
        if user_id is None:
            return jsonify({"error": "Unauthorized"}), 401, {"WWW-Authenticate": "Basic realm=\"TicTacToe\""}
        return jsonify({"userId": str(user_id)}), 200

    return bp
