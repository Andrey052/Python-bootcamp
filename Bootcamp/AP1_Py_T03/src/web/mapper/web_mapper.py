from uuid import UUID

from domain.model.board_model import Board
from domain.model.game_model import Game
from web.model.web_board_model import WebBoard
from web.model.web_game_model import WebGame


def web_to_domain(web_game: WebGame) -> Game:
    return Game(
        id=UUID(web_game.id),
        board=Board(grid=[row[:] for row in web_game.board.grid])
    )


def domain_to_web(game: Game) -> WebGame:
    return WebGame(
        id=str(game.id),
        board=WebBoard(grid=[row[:] for row in game.board.grid])
    )