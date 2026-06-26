import random
from uuid import UUID

from datasource.repository.game_repository_interface import GameRepositoryInterface
from domain.model.board_model import EMPTY, CROSS, NOUGHT
from domain.model.game_model import Game, GameState, ComputerDifficulty
from domain.service.game_service_interface import GameServiceInterface


class GameService(GameServiceInterface):
    def __init__(self, repository: GameRepositoryInterface):
        self.repository = repository

    def create_game(
        self,
        owner_id: UUID,
        vs_computer: bool,
        computer_difficulty: ComputerDifficulty | str = ComputerDifficulty.HARD,
    ) -> Game:
        difficulty = self._normalize_difficulty(computer_difficulty)

        game = Game(
            player_x_id=owner_id,
            player_o_id=None,
            current_turn_id=owner_id if vs_computer else None,
            winner_id=None,
            state=GameState.TURN if vs_computer else GameState.WAITING_FOR_PLAYERS,
            vs_computer=vs_computer,
            computer_difficulty=difficulty,
        )

        self.repository.save(game)
        return game

    def join_game(self, game: Game, user_id: UUID) -> bool:
        if game.vs_computer:
            return False

        if game.state != GameState.WAITING_FOR_PLAYERS:
            return False

        if game.player_x_id == user_id:
            return False

        game.player_o_id = user_id
        game.current_turn_id = game.player_x_id
        game.state = GameState.TURN

        self.repository.save(game)
        return True

    def make_move(self, game: Game, user_id: UUID, row: int, col: int) -> bool:
        if game.state != GameState.TURN:
            return False

        if game.current_turn_id != user_id:
            return False

        if row not in range(3) or col not in range(3):
            return False

        if game.board.grid[row][col] != EMPTY:
            return False

        mark = self._mark_for_user(game, user_id)
        if mark is None:
            return False

        game.board.grid[row][col] = mark
        self._refresh_state_after_move(game)

        if game.state == GameState.TURN:
            if game.vs_computer:
                self.repository.save(game)
                self.get_next_move(game)
                return True

            game.current_turn_id = (
                game.player_o_id
                if user_id == game.player_x_id
                else game.player_x_id
            )

        self.repository.save(game)
        return True

    def get_next_move(self, game: Game) -> Game:
        if game.state != GameState.TURN:
            return game

        if not game.vs_computer:
            return game

        difficulty = self._normalize_difficulty(game.computer_difficulty)

        if difficulty == ComputerDifficulty.EASY:
            move = self._random_move(game.board.grid)
        elif difficulty == ComputerDifficulty.MEDIUM:
            move = self._medium_move(game.board.grid)
        else:
            move = self._best_move(game.board.grid)

        if move is not None:
            row, col = move
            game.board.grid[row][col] = NOUGHT
            self._refresh_state_after_move(game)

            if game.state == GameState.TURN:
                game.current_turn_id = game.player_x_id

            self.repository.save(game)

        return game

    def validate_board(self, old_game: Game, new_game: Game) -> bool:
        changes = []

        for i in range(3):
            for j in range(3):
                old_val = old_game.board.grid[i][j]
                new_val = new_game.board.grid[i][j]

                if new_val not in (EMPTY, CROSS, NOUGHT):
                    return False

                if old_val != EMPTY and old_val != new_val:
                    return False

                if old_val == EMPTY and new_val != EMPTY:
                    changes.append((i, j))

        return len(changes) == 1

    def is_game_over(self, game: Game) -> bool:
        return game.state in (GameState.DRAW, GameState.WIN)

    def determine_result(self, game: Game) -> int | None:
        return self._evaluate(game.board.grid)

    def get_finished_games_by_user(self, user_id: UUID) -> list[Game]:
        return self.repository.list_finished_by_user(user_id)

    def get_leaderboard(self, limit: int) -> list:
        return self.repository.get_leaderboard(limit)

    def _normalize_difficulty(self, difficulty: ComputerDifficulty | str | None) -> ComputerDifficulty:
        if isinstance(difficulty, ComputerDifficulty):
            return difficulty

        try:
            return ComputerDifficulty(str(difficulty).lower())
        except ValueError:
            return ComputerDifficulty.HARD

    def _mark_for_user(self, game: Game, user_id: UUID) -> int | None:
        if game.player_x_id == user_id:
            return CROSS

        if game.player_o_id == user_id:
            return NOUGHT

        return None

    def _refresh_state_after_move(self, game: Game) -> None:
        result = self._evaluate(game.board.grid)

        if result == CROSS:
            game.state = GameState.WIN
            game.winner_id = game.player_x_id
            game.current_turn_id = None

        elif result == NOUGHT:
            game.state = GameState.WIN
            game.winner_id = None if game.vs_computer else game.player_o_id
            game.current_turn_id = None

        elif result == 0:
            game.state = GameState.DRAW
            game.winner_id = None
            game.current_turn_id = None

    def _available_moves(self, board: list[list[int]]) -> list[tuple[int, int]]:
        return [
            (row, col)
            for row in range(3)
            for col in range(3)
            if board[row][col] == EMPTY
        ]

    def _random_move(self, board: list[list[int]]) -> tuple[int, int] | None:
        moves = self._available_moves(board)
        return random.choice(moves) if moves else None

    def _medium_move(self, board: list[list[int]]) -> tuple[int, int] | None:
        winning_move = self._find_finishing_move(board, NOUGHT)
        if winning_move is not None:
            return winning_move

        blocking_move = self._find_finishing_move(board, CROSS)
        if blocking_move is not None:
            return blocking_move

        return self._random_move(board)

    def _find_finishing_move(self, board: list[list[int]], mark: int) -> tuple[int, int] | None:
        for row, col in self._available_moves(board):
            board[row][col] = mark
            result = self._evaluate(board)
            board[row][col] = EMPTY

            if result == mark:
                return row, col

        return None

    def _best_move(self, board: list[list[int]]) -> tuple[int, int] | None:
        best_score = float("-inf")
        best_move = None

        for row, col in self._available_moves(board):
            board[row][col] = NOUGHT
            score = self._minimax(board, 0, False)
            board[row][col] = EMPTY

            if score > best_score:
                best_score = score
                best_move = (row, col)

        return best_move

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

            for row, col in self._available_moves(board):
                board[row][col] = NOUGHT
                score = self._minimax(board, depth + 1, False)
                board[row][col] = EMPTY
                best_score = max(best_score, score)

            return best_score

        best_score = float("inf")

        for row, col in self._available_moves(board):
            board[row][col] = CROSS
            score = self._minimax(board, depth + 1, True)
            board[row][col] = EMPTY
            best_score = min(best_score, score)

        return best_score

    def _evaluate(self, board: list[list[int]]) -> int | None:
        lines = []

        lines.extend(board)

        for col in range(3):
            lines.append([board[0][col], board[1][col], board[2][col]])

        lines.append([board[0][0], board[1][1], board[2][2]])
        lines.append([board[0][2], board[1][1], board[2][0]])

        for line in lines:
            if line == [CROSS, CROSS, CROSS]:
                return CROSS

            if line == [NOUGHT, NOUGHT, NOUGHT]:
                return NOUGHT

        if all(cell != EMPTY for row in board for cell in row):
            return 0

        return None
