import random
from .models import Character, Enemy
from .enums import EnemyType, ItemType


def hit_success(attacker_agility: int, defender_agility: int) -> bool:
    chance = 60 + (attacker_agility - defender_agility) * 5
    chance = max(10, min(90, chance))
    return random.randint(1, 100) <= chance


def calculate_player_damage(player: Character) -> int:
    weapon_bonus = player.weapon.strength if player.weapon else 0
    return max(1, player.strength + weapon_bonus + random.randint(-2, 2))


def calculate_enemy_damage(enemy: Enemy) -> int:
    return max(1, enemy.strength + random.randint(-2, 2))


def player_attack(player: Character, enemy: Enemy) -> tuple[bool, int]:
    if enemy.type == EnemyType.VAMPIRE and enemy.first_hit_missed:
        enemy.first_hit_missed = False
        return False, 0

    if not hit_success(player.agility, enemy.agility):
        return False, 0

    damage = calculate_player_damage(player)
    enemy.health -= damage

    return True, damage


def enemy_attack(enemy: Enemy, player: Character) -> tuple[bool, int]:
    if enemy.type == EnemyType.OGRE and enemy.rest_turn:
        enemy.rest_turn = False
        return False, 0

    if not hit_success(enemy.agility, player.agility):
        return False, 0

    damage = calculate_enemy_damage(enemy)
    player.health -= damage

    if enemy.type == EnemyType.VAMPIRE:
        player.max_health = max(1, player.max_health - 1)
        player.health = min(player.health, player.max_health)

    if enemy.type == EnemyType.SNAKE_MAGE:
        if random.randint(1, 100) <= 25:
            player.sleeping_turns = 1

    if enemy.type == EnemyType.OGRE:
        enemy.rest_turn = True

    return True, damage


def treasure_reward(enemy: Enemy) -> int:
    base = enemy.hostility + enemy.strength + enemy.agility + enemy.max_health // 3
    return random.randint(base // 2, base)