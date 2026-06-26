from uuid import UUID

from domain.model.board_model import EMPTY, CROSS, NOUGHT
from domain.model.game_model import Game
from domain.service.game_service_interface import GameServiceInterface
from datasource.repository.game_repository_interface import GameRepositoryInterface


class GameService(GameServiceInterface):
    def __init__(self, repository: GameRepositoryInterface):
        self.repository = repository

    def get_next_move(self, game: Game) -> Game:
        if self.is_game_over(game):
            return game

        board = [row[:] for row in game.board.grid]
        best_score = float("-inf")
        best_move = None

        for i in range(3):
            for j in range(3):
                if board[i][j] == EMPTY:
                    board[i][j] = NOUGHT
                    score = self._minimax(board, 0, False)
                    board[i][j] = EMPTY

                    if score > best_score:
                        best_score = score
                        best_move = (i, j)

        if best_move is not None:
            i, j = best_move
            game.board.grid[i][j] = NOUGHT
            self.repository.save(game)

        return game

    def validate_board(self, old_game: Game, new_game: Game) -> bool:
        if old_game.id != new_game.id:
            return False

        old_board = old_game.board.grid
        new_board = new_game.board.grid
        changes = 0

        for i in range(3):
            for j in range(3):
                old_val = old_board[i][j]
                new_val = new_board[i][j]

                if new_val not in (EMPTY, CROSS, NOUGHT):
                    return False

                # нельзя менять уже занятые клетки
                if old_val != EMPTY and old_val != new_val:
                    return False

                # новая клетка должна стать именно ходом игрока
                if old_val == EMPTY and new_val != EMPTY:
                    if new_val != CROSS:
                        return False
                    changes += 1

        # пользователь должен сделать ровно один ход
        return changes == 1

    def is_game_over(self, game: Game) -> bool:
        return self._evaluate(game.board.grid) is not None

    def determine_result(self, game: Game) -> int | None:
        """
        Возвращает:
        1  -> победил игрок (CROSS)
        2  -> победил компьютер (NOUGHT)
        0  -> ничья
        None -> игра продолжается
        """
        return self._evaluate(game.board.grid)

    def _minimax(self, board: list[list[int]], depth: int, is_maximizing: bool) -> int:
        result = self._evaluate(board)

        if result == NOUGHT:
            return 10 - depth
        if result == CROSS:
            return depth - 10
        if result == 0:
            return 0

        if is_maximizing:
            best_score = float("-inf")
            for i in range(3):
                for j in range(3):
                    if board[i][j] == EMPTY:
                        board[i][j] = NOUGHT
                        score = self._minimax(board, depth + 1, False)
                        board[i][j] = EMPTY
                        best_score = max(best_score, score)
            return best_score

        best_score = float("inf")
        for i in range(3):
            for j in range(3):
                if board[i][j] == EMPTY:
                    board[i][j] = CROSS
                    score = self._minimax(board, depth + 1, True)
                    board[i][j] = EMPTY
                    best_score = min(best_score, score)
        return best_score

    def _evaluate(self, board: list[list[int]]) -> int | None:
        # строки
        for row in board:
            if row[0] == row[1] == row[2] == CROSS:
                return CROSS
            if row[0] == row[1] == row[2] == NOUGHT:
                return NOUGHT

        # столбцы
        for col in range(3):
            if board[0][col] == board[1][col] == board[2][col] == CROSS:
                return CROSS
            if board[0][col] == board[1][col] == board[2][col] == NOUGHT:
                return NOUGHT

        # диагонали
        if board[0][0] == board[1][1] == board[2][2] == CROSS:
            return CROSS
        if board[0][0] == board[1][1] == board[2][2] == NOUGHT:
            return NOUGHT

        if board[0][2] == board[1][1] == board[2][0] == CROSS:
            return CROSS
        if board[0][2] == board[1][1] == board[2][0] == NOUGHT:
            return NOUGHT

        # ничья
        if all(cell != EMPTY for row in board for cell in row):
            return 0

        # игра продолжается
        return None