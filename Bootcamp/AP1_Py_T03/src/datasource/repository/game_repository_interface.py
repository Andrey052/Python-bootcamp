from abc import ABC, abstractmethod
from uuid import UUID

from domain.model.game_model import Game


class GameRepositoryInterface(ABC):

    @abstractmethod
    def save(self, game: Game) -> None:
        pass

    @abstractmethod
    def get(self, game_id: UUID) -> Game | None:
        pass