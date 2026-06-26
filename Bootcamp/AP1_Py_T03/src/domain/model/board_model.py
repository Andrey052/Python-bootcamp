from dataclasses import dataclass, field
from typing import List

EMPTY = 0
CROSS = 1      # игрок
NOUGHT = 2     # компьютер


@dataclass
class Board:
    size: int = 3
    grid: List[List[int]] = field(default_factory=lambda: [[EMPTY] * 3 for _ in range(3)])

    def copy(self) -> "Board":
        return Board(
            size=self.size,
            grid=[row[:] for row in self.grid]
        )