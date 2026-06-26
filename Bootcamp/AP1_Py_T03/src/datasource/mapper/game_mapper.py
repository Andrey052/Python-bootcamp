from uuid import UUID

from domain.model.board_model import Board
from domain.model.game_model import Game
from datasource.model.ds_board_model import DSBoard
from datasource.model.ds_game_model import DSGame


def domain_to_ds(game: Game) -> DSGame:
    return DSGame(
        id=str(game.id),
        board=DSBoard(grid=[row[:] for row in game.board.grid])
    )


def ds_to_domain(ds_game: DSGame) -> Game:
    return Game(
        id=UUID(ds_game.id),
        board=Board(grid=[row[:] for row in ds_game.board.grid])
    )