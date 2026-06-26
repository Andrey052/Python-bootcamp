from uuid import UUID

from flask import Blueprint, g, jsonify, request

from datasource.repository.game_repository_interface import GameRepositoryInterface
from domain.model.board_model import EMPTY
from domain.service.game_service_impl import GameService
from web.mapper.web_mapper import game_to_dict
from web.module.user_authenticator import UserAuthenticator


def _parse_bool(value, default: bool = False) -> bool:
    if isinstance(value, bool):
        return value

    if isinstance(value, str):
        return value.lower() in ("true", "1", "yes", "y")

    return default


def create_game_controller(service: GameService, repository: GameRepositoryInterface, authenticator: UserAuthenticator) -> Blueprint:
    bp = Blueprint("game_controller", __name__)

    @bp.route("", methods=["POST"])
    @authenticator.require_auth
    def create_game():
        data = request.get_json(silent=True) or {}

        vs_computer = _parse_bool(data.get("vsComputer"), default=True)
        computer_difficulty = data.get("computerDifficulty", "hard")

        game = service.create_game(
            g.current_user_id,
            vs_computer,
            computer_difficulty,
        )

        return jsonify(game_to_dict(game)), 201

    @bp.route("/available", methods=["GET"])
    @authenticator.require_auth
    def available_games():
        games = repository.list_available()
        return jsonify([game_to_dict(game) for game in games]), 200

    @bp.route("/my", methods=["GET"])
    @authenticator.require_auth
    def my_games():
        games = repository.list_by_user(g.current_user_id)
        return jsonify([game_to_dict(game) for game in games]), 200

    @bp.route("/<string:game_id>", methods=["GET"])
    @authenticator.require_auth
    def get_game(game_id: str):
        game = _load_game(repository, game_id)
        if game is None:
            return jsonify({"error": "Game not found"}), 404
        return jsonify(game_to_dict(game)), 200

    @bp.route("/<string:game_id>/join", methods=["POST"])
    @authenticator.require_auth
    def join_game(game_id: str):
        game = _load_game(repository, game_id)
        if game is None:
            return jsonify({"error": "Game not found"}), 404
        if not service.join_game(game, g.current_user_id):
            return jsonify({"error": "Cannot join this game"}), 400
        return jsonify(game_to_dict(game)), 200

    @bp.route("/<string:game_id>/move", methods=["POST"])
    @authenticator.require_auth
    def make_move(game_id: str):
        game = _load_game(repository, game_id)
        if game is None:
            return jsonify({"error": "Game not found"}), 404

        data = request.get_json(silent=True) or {}
        row, col = _extract_move(game, data)

        if row is None or col is None:
            return jsonify({"error": "Request must contain row and col, or a board with exactly one new move"}), 400

        if not service.make_move(game, g.current_user_id, row, col):
            return jsonify({"error": "Invalid move"}), 400

        fresh_game = repository.get(game.id) or game
        return jsonify(game_to_dict(fresh_game)), 200

    @bp.route("/<string:game_id>", methods=["POST"])
    @authenticator.require_auth
    def play_game(game_id: str):
        return make_move(game_id)

    @bp.route("/history", methods=["GET"])
    @authenticator.require_auth
    def history():
        games = service.get_finished_games_by_user(g.current_user_id)
        return jsonify([game_to_dict(game) for game in games]), 200

    @bp.route("/leaderboard", methods=["GET"])
    @authenticator.require_auth
    def leaderboard():
        try:
            limit = int(request.args.get("n", 10))
        except ValueError:
            return jsonify({"error": "n must be integer"}), 400

        if limit <= 0:
            return jsonify({"error": "n must be positive"}), 400

        leaders = service.get_leaderboard(limit)
        return jsonify(leaders), 200

    return bp


def _load_game(repository: GameRepositoryInterface, game_id: str):
    try:
        return repository.get(UUID(game_id))
    except ValueError:
        return None


def _extract_move(game, data: dict):
    if "row" in data and "col" in data:
        return data.get("row"), data.get("col")

    board = data.get("board")

    if not isinstance(board, list) or len(board) != 3:
        return None, None

    changes = []

    for i in range(3):
        if not isinstance(board[i], list) or len(board[i]) != 3:
            return None, None

        for j in range(3):
            if game.board.grid[i][j] == EMPTY and board[i][j] != EMPTY:
                changes.append((i, j))

    return changes[0] if len(changes) == 1 else (None, None)
