from uuid import UUID

from flask import Blueprint, jsonify, request

from datasource.repository.game_repository_interface import GameRepositoryInterface
from domain.model.game_model import Game
from domain.service.game_service_impl import GameService
from web.mapper.web_mapper import domain_to_web, web_to_domain
from web.model.web_board_model import WebBoard
from web.model.web_game_model import WebGame


def create_game_controller(service: GameService, repository: GameRepositoryInterface) -> Blueprint:
    bp = Blueprint("game_controller", __name__)

    @bp.route("", methods=["POST"])
    def create_game():
        game = Game()
        repository.save(game)

        web_game = domain_to_web(game)
        return jsonify({
            "id": web_game.id,
            "board": web_game.board.grid
        }), 201

    @bp.route("/<string:game_id>", methods=["POST"])
    def play_game(game_id: str):
        try:
            game_uuid = UUID(game_id)
        except ValueError:
            return jsonify({"error": "Invalid UUID format"}), 400

        original_game = repository.get(game_uuid)
        if original_game is None:
            return jsonify({"error": "Game not found"}), 404

        data = request.get_json(silent=True)
        if not data or "board" not in data:
            return jsonify({"error": "Request body must contain 'board'"}), 400

        board_data = data["board"]
        if not isinstance(board_data, list) or len(board_data) != 3:
            return jsonify({"error": "Board must be a 3x3 matrix"}), 400

        if any(not isinstance(row, list) or len(row) != 3 for row in board_data):
            return jsonify({"error": "Board must be a 3x3 matrix"}), 400

        user_web_game = WebGame(
            id=game_id,
            board=WebBoard(grid=board_data)
        )
        user_game = web_to_domain(user_web_game)

        if not service.validate_board(original_game, user_game):
            return jsonify({"error": "Invalid game board: previous moves were changed or move is incorrect"}), 400

        repository.save(user_game)

        if service.is_game_over(user_game):
            result = service.determine_result(user_game)
            return jsonify(_build_result_response(user_game, result)), 200

        updated_game = service.get_next_move(user_game)

        if service.is_game_over(updated_game):
            result = service.determine_result(updated_game)
            return jsonify(_build_result_response(updated_game, result)), 200

        web_game = domain_to_web(updated_game)
        return jsonify({
            "message": "Game continues",
            "id": web_game.id,
            "board": web_game.board.grid
        }), 200

    return bp


def _build_result_response(game: Game, result: int | None) -> dict:
    messages = {
        1: "You won!",
        2: "Computer won!",
        0: "It's a draw!"
    }

    return {
        "message": messages.get(result, "Game finished"),
        "id": str(game.id),
        "board": [row[:] for row in game.board.grid]
    }