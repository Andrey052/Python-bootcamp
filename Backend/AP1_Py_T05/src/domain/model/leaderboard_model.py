from dataclasses import dataclass
from uuid import UUID


@dataclass
class LeaderboardItem:
    user_id: UUID
    login: str
    win_ratio: float