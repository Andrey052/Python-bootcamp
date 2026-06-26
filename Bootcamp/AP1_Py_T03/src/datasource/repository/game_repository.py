from uuid import UUID

from datasource.mapper.game_mapper import domain_to_ds, ds_to_domain
from datasource.repository.game_repository_interface import GameRepositoryInterface
from datasource.storage.game_storage import GameStorage
from domain.model.game_model import Game


class GameRepository(GameRepositoryInterface):
    def __init__(self, storage: GameStorage):
        self.storage = storage

    def save(self, game: Game) -> None:
        ds_game = domain_to_ds(game)
        self.storage.save_game(ds_game)

    def get(self, game_id: UUID) -> Game | None:
        ds_game = self.storage.get_game(str(game_id))
        if ds_game is None:
            return None
        return ds_to_domain(ds_game)