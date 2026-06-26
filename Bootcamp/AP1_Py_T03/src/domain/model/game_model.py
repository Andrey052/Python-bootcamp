from dataclasses import dataclass, field
from uuid import UUID, uuid4

from domain.model.board_model import Board


@dataclass
class Game:
    id: UUID = field(default_factory=uuid4)
    board: Board = field(default_factory=Board)