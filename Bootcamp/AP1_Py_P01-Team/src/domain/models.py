from __future__ import annotations
from dataclasses import dataclass, field
from .enums import EnemyType, ItemType, TileType


@dataclass(frozen=True)
class Position:
    x: int
    y: int


@dataclass
class Item:
    type: ItemType
    subtype: str = ""
    health: int = 0
    max_health: int = 0
    agility: int = 0
    strength: int = 0
    cost: int = 0
    duration: int = 0
    key_color: str = ""


@dataclass
class Backpack:
    items: dict = field(default_factory=dict)
    treasures: int = 0
    keys: set[str] = field(default_factory=set)

    def add(self, item: Item) -> bool:
        if item.type == ItemType.TREASURE:
            self.treasures += item.cost
            return True

        if item.type == ItemType.KEY:
            self.keys.add(item.key_color)
            return True

        bucket = self.items.setdefault(item.type, [])

        if len(bucket) >= 9:
            return False

        bucket.append(item)
        return True


@dataclass
class Character:
    position: Position
    max_health: int = 30
    health: int = 30
    agility: int = 8
    strength: int = 5
    weapon: Item | None = None
    backpack: Backpack = field(default_factory=Backpack)
    sleeping_turns: int = 0
    active_effects: list[ActiveEffect] = field(default_factory=list)

    @property
    def is_alive(self) -> bool:
        return self.health > 0


@dataclass
class Enemy:
    type: EnemyType
    position: Position
    max_health: int
    health: int
    agility: int
    strength: int
    hostility: int
    first_hit_missed: bool = False
    invisible: bool = False
    rest_turn: bool = False

    @property
    def is_alive(self) -> bool:
        return self.health > 0


@dataclass
class Room:
    id: int
    x: int
    y: int
    width: int
    height: int
    is_start: bool = False
    is_exit: bool = False

    def contains(self, pos: Position) -> bool:
        return (
            self.x <= pos.x < self.x + self.width
            and self.y <= pos.y < self.y + self.height
        )

    def center(self) -> Position:
        return Position(
            self.x + self.width // 2,
            self.y + self.height // 2,
        )


@dataclass
class Level:
    index: int
    width: int
    height: int
    tiles: list[list[TileType]]
    rooms: list[Room]
    corridors: list[Corridor] = field(default_factory=list)
    enemies: list[Enemy] = field(default_factory=list)
    items: dict[Position, Item] = field(default_factory=dict)
    exit_position: Position | None = None

    visible: set[Position] = field(default_factory=set)
    explored: set[Position] = field(default_factory=set)
    explored_rooms: set[int] = field(default_factory=set)


@dataclass
class GameStats:
    treasures: int = 0
    reached_level: int = 1
    killed_enemies: int = 0
    eaten_food: int = 0
    used_elixirs: int = 0
    used_scrolls: int = 0
    hits_dealt: int = 0
    hits_taken: int = 0
    steps: int = 0
    damage_taken: int = 0
    damage_dealt: int = 0
    levels_completed: int = 0


@dataclass
class BalanceState:
    difficulty_modifier: int = 0
    last_level_health_percent: int = 100


@dataclass
class GameSession:
    player: Character
    current_level: Level
    level_index: int = 1
    stats: GameStats = field(default_factory=GameStats)
    is_finished: bool = False
    is_victory: bool = False

    view_mode: str = "2d"
    player_angle: float = 0.0

    balance: BalanceState = field(default_factory=BalanceState)

@dataclass
class Corridor:
    start_room_id: int
    end_room_id: int
    points: list[Position]

@dataclass
class ActiveEffect:
    strength: int = 0
    agility: int = 0
    max_health: int = 0
    turns_left: int = 0