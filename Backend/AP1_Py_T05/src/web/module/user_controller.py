from uuid import UUID

from flask import Blueprint, g, jsonify

from domain.service.user_service import UserService
from web.mapper.web_mapper import user_to_dict
from web.module.user_authenticator import UserAuthenticator


def create_user_controller(user_service: UserService, authenticator: UserAuthenticator) -> Blueprint:
    bp = Blueprint("user_controller", __name__)

    @bp.route("/me", methods=["GET"])
    @authenticator.require_auth
    def get_current_user():
        user = user_service.get(g.current_user_id)

        if user is None:
            return jsonify({"error": "User not found"}), 404

        return jsonify(user_to_dict(user)), 200

    @bp.route("/<string:user_id>", methods=["GET"])
    @authenticator.require_auth
    def get_user(user_id: str):
        try:
            user = user_service.get(UUID(user_id))
        except ValueError:
            return jsonify({"error": "Invalid UUID format"}), 400
        if user is None:
            return jsonify({"error": "User not found"}), 404
        return jsonify(user_to_dict(user)), 200

    return bp
