from abc import ABC, abstractmethod

from domain.model.game_model import Game


class GameServiceInterface(ABC):

    @abstractmethod
    def get_next_move(self, game: Game) -> Game:
        """Вычисляет следующий ход компьютера алгоритмом Минимакс."""
        pass

    @abstractmethod
    def validate_board(self, old_game: Game, new_game: Game) -> bool:
        """Проверяет, что пользователь не изменил предыдущие ходы и сделал ровно один свой ход."""
        pass

    @abstractmethod
    def is_game_over(self, game: Game) -> bool:
        """Проверяет, завершена ли игра."""
        pass