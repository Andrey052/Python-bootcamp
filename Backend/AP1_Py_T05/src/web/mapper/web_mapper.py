from domain.model.game_model import Game
from domain.model.user_model import User


def game_to_dict(game: Game) -> dict:
    return {
        "id": str(game.id),
        "board": [row[:] for row in game.board.grid],
        "state": game.state.value,
        "vsComputer": game.vs_computer,
        "computerDifficulty": game.computer_difficulty.value,
        "playerXId": str(game.player_x_id) if game.player_x_id else None,
        "playerOId": str(game.player_o_id) if game.player_o_id else None,
        "currentTurnId": str(game.current_turn_id) if game.current_turn_id else None,
        "winnerId": str(game.winner_id) if game.winner_id else None,
        "marks": {"X": game.x_mark, "O": game.o_mark},
        "createdAt": game.created_at.isoformat() if game.created_at else None,
    }


def user_to_dict(user: User) -> dict:
    return {"id": str(user.id), "login": user.login}
