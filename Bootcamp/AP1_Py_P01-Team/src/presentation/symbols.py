from domain.enums import EnemyType, ItemType


ENEMY_CHARS = {
    EnemyType.ZOMBIE: "z",
    EnemyType.VAMPIRE: "v",
    EnemyType.GHOST: "g",
    EnemyType.OGRE: "O",
    EnemyType.SNAKE_MAGE: "s",
    EnemyType.MIMIC: "m",
}

ITEM_CHARS = {
    ItemType.FOOD: "f",
    ItemType.ELIXIR: "!",
    ItemType.SCROLL: "?",
    ItemType.WEAPON: ")",
    ItemType.TREASURE: "$",
    ItemType.KEY: "k",
}