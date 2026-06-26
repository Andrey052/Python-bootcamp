from uuid import UUID

from datasource.model.ds_game_model import DSGame
from domain.model.board_model import Board
from domain.model.game_model import Game, GameState, ComputerDifficulty


def _uuid_or_none(value: str | None):
    return UUID(value) if value else None


def _difficulty_or_default(value: str | None) -> ComputerDifficulty:
    if not value:
        return ComputerDifficulty.HARD

    try:
        return ComputerDifficulty(value)
    except ValueError:
        return ComputerDifficulty.HARD


def domain_to_ds(game: Game) -> DSGame:
    return DSGame(
        id=str(game.id),
        board=[row[:] for row in game.board.grid],
        player_x_id=str(game.player_x_id) if game.player_x_id else None,
        player_o_id=str(game.player_o_id) if game.player_o_id else None,
        current_turn_id=str(game.current_turn_id) if game.current_turn_id else None,
        winner_id=str(game.winner_id) if game.winner_id else None,
        state=game.state.value,
        vs_computer=game.vs_computer,
        computer_difficulty=game.computer_difficulty.value,
        x_mark=game.x_mark,
        o_mark=game.o_mark,
        created_at=game.created_at,
    )


def update_ds_from_domain(ds_game: DSGame, game: Game) -> DSGame:
    ds_game.board = [row[:] for row in game.board.grid]
    ds_game.player_x_id = str(game.player_x_id) if game.player_x_id else None
    ds_game.player_o_id = str(game.player_o_id) if game.player_o_id else None
    ds_game.current_turn_id = str(game.current_turn_id) if game.current_turn_id else None
    ds_game.winner_id = str(game.winner_id) if game.winner_id else None
    ds_game.state = game.state.value
    ds_game.vs_computer = game.vs_computer
    ds_game.computer_difficulty = game.computer_difficulty.value
    ds_game.x_mark = game.x_mark
    ds_game.o_mark = game.o_mark
    return ds_game


def ds_to_domain(ds_game: DSGame) -> Game:
    return Game(
        id=UUID(ds_game.id),
        board=Board(grid=[row[:] for row in ds_game.board]),
        player_x_id=_uuid_or_none(ds_game.player_x_id),
        player_o_id=_uuid_or_none(ds_game.player_o_id),
        current_turn_id=_uuid_or_none(ds_game.current_turn_id),
        winner_id=_uuid_or_none(ds_game.winner_id),
        state=GameState(ds_game.state),
        vs_computer=ds_game.vs_computer,
        computer_difficulty=_difficulty_or_default(ds_game.computer_difficulty),
        x_mark=ds_game.x_mark,
        o_mark=ds_game.o_mark,
        created_at=ds_game.created_at,
    )
