from uuid import UUID

from datasource.database import db
from datasource.mapper.game_mapper import domain_to_ds, ds_to_domain, update_ds_from_domain
from datasource.model.ds_game_model import DSGame
from datasource.repository.game_repository_interface import GameRepositoryInterface
from domain.model.game_model import Game, GameState


class GameRepository(GameRepositoryInterface):
    def save(self, game: Game) -> None:
        ds_game = db.session.get(DSGame, str(game.id))

        if ds_game is None:
            db.session.add(domain_to_ds(game))
        else:
            update_ds_from_domain(ds_game, game)

        db.session.commit()

    def get(self, game_id: UUID) -> Game | None:
        ds_game = db.session.get(DSGame, str(game_id))
        return ds_to_domain(ds_game) if ds_game else None

    def list_available(self) -> list[Game]:
        rows = DSGame.query.filter_by(
            state=GameState.WAITING_FOR_PLAYERS.value,
            vs_computer=False,
        ).all()

        return [ds_to_domain(row) for row in rows]

    def list_by_user(self, user_id: UUID) -> list[Game]:
        uid = str(user_id)

        rows = DSGame.query.filter(
            (DSGame.player_x_id == uid) | (DSGame.player_o_id == uid)
        ).all()

        return [ds_to_domain(row) for row in rows]