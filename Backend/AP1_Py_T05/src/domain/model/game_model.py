from dataclasses import dataclass, field
from enum import Enum
from uuid import UUID, uuid4
from datetime import datetime

from domain.model.board_model import Board, CROSS, NOUGHT


class GameState(str, Enum):
    WAITING_FOR_PLAYERS = "WAITING_FOR_PLAYERS"
    TURN = "TURN"
    DRAW = "DRAW"
    WIN = "WIN"


class ComputerDifficulty(str, Enum):
    EASY = "easy"
    MEDIUM = "medium"
    HARD = "hard"


@dataclass
class Game:
    id: UUID = field(default_factory=uuid4)
    board: Board = field(default_factory=Board)

    player_x_id: UUID | None = None
    player_o_id: UUID | None = None
    current_turn_id: UUID | None = None
    winner_id: UUID | None = None

    state: GameState = GameState.WAITING_FOR_PLAYERS
    vs_computer: bool = True
    computer_difficulty: ComputerDifficulty = ComputerDifficulty.HARD

    x_mark: int = CROSS
    o_mark: int = NOUGHT

    created_at: datetime = field(default_factory=datetime.utcnow)
