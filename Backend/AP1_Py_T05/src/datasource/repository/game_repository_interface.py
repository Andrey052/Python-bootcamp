from abc import ABC, abstractmethod
from uuid import UUID
from domain.model.game_model import Game


class GameRepositoryInterface(ABC):
    @abstractmethod
    def save(self, game: Game) -> None: pass
    @abstractmethod
    def get(self, game_id: UUID) -> Game | None: pass
    @abstractmethod
    def list_available(self) -> list[Game]: pass
    @abstractmethod
    def list_by_user(self, user_id: UUID) -> list[Game]: pass
    @abstractmethod
    def list_finished_by_user(self, user_id: UUID) -> list[Game]:
        pass
    @abstractmethod
    def get_leaderboard(self, limit: int) -> list:
        pass