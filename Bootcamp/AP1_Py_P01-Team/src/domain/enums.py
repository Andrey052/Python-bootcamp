from enum import Enum


class EnemyType(Enum):
    ZOMBIE = "zombie"
    VAMPIRE = "vampire"
    GHOST = "ghost"
    OGRE = "ogre"
    SNAKE_MAGE = "snake_mage"
    MIMIC = "mimic"


class ItemType(Enum):
    FOOD = "food"
    ELIXIR = "elixir"
    SCROLL = "scroll"
    WEAPON = "weapon"
    TREASURE = "treasure"
    KEY = "key"


class TileType(Enum):
    EMPTY = " "
    FLOOR = "."
    WALL = "#"
    CORRIDOR = "+"
    EXIT = ">"
    DOOR_RED = "R"
    DOOR_BLUE = "B"
    DOOR_GREEN = "G"


class KeyColor(Enum):
    RED = "red"
    BLUE = "blue"
    GREEN = "green"