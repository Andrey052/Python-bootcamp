from abc import ABC, abstractmethod
from uuid import UUID
from domain.model.game_model import Game, ComputerDifficulty


class GameServiceInterface(ABC):
    @abstractmethod
    def create_game(
        self,
        owner_id: UUID,
        vs_computer: bool,
        computer_difficulty: ComputerDifficulty | str = ComputerDifficulty.HARD,
    ) -> Game:
        pass

    @abstractmethod
    def join_game(self, game: Game, user_id: UUID) -> bool:
        pass

    @abstractmethod
    def make_move(self, game: Game, user_id: UUID, row: int, col: int) -> bool:
        pass

    @abstractmethod
    def get_next_move(self, game: Game) -> Game:
        pass

    @abstractmethod
    def get_finished_games_by_user(self, user_id: UUID) -> list[Game]:
        pass

    @abstractmethod
    def get_leaderboard(self, limit: int) -> list:
        pass
