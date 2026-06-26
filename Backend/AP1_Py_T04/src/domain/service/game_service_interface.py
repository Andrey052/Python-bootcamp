from abc import ABC, abstractmethod
from uuid import UUID
from domain.model.game_model import Game


class GameServiceInterface(ABC):
    @abstractmethod
    def create_game(self, owner_id: UUID, vs_computer: bool) -> Game: pass
    @abstractmethod
    def join_game(self, game: Game, user_id: UUID) -> bool: pass
    @abstractmethod
    def make_move(self, game: Game, user_id: UUID, row: int, col: int) -> bool: pass
    @abstractmethod
    def get_next_move(self, game: Game) -> Game: pass
