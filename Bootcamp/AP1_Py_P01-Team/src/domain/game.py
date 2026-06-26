import random
from collections import deque

from .models import GameSession, Character, Position, ActiveEffect
from .level_generator import LevelGenerator
from .combat import player_attack, enemy_attack, treasure_reward
from .enums import TileType, ItemType, EnemyType


DIRECTIONS = {
    "w": (0, -1),
    "s": (0, 1),
    "a": (-1, 0),
    "d": (1, 0),
}

DIAGONAL_DIRECTIONS = [
    (-1, -1),
    (1, -1),
    (-1, 1),
    (1, 1),
]


class GameService:
    def __init__(self):
        self.generator = LevelGenerator()

    def new_game(self) -> GameSession:
        level = self.generator.generate(1, 0)
        start_room = next(room for room in level.rooms if room.is_start)
        player = Character(position=self.random_room_position(start_room))

        session = GameSession(player=player, current_level=level)
        self.update_visibility(session)

        return session

    def random_room_position(self, room):
        return Position(
            random.randint(room.x + 1, room.x + room.width - 2),
            random.randint(room.y + 1, room.y + room.height - 2),
        )

    def move_player(self, session: GameSession, direction: str):
        if direction not in DIRECTIONS:
            return

        if session.player.sleeping_turns > 0:
            session.player.sleeping_turns -= 1
            self.update_visibility(session)
            self.enemy_turn(session)
            self.update_effects(session)
            self.check_game_over(session)
            return

        dx, dy = DIRECTIONS[direction]
        old = session.player.position
        new = Position(old.x + dx, old.y + dy)

        enemy = self.enemy_at(session, new)

        if enemy:
            hit, damage = player_attack(session.player, enemy)

            if hit:
                session.stats.hits_dealt += 1
                session.stats.damage_dealt += damage

            if not enemy.is_alive:
                session.current_level.enemies.remove(enemy)

                reward = treasure_reward(enemy)

                session.player.backpack.treasures += reward
                session.stats.treasures += reward
                session.stats.killed_enemies += 1

            self.update_visibility(session)
            self.enemy_turn(session)
            self.update_effects(session)
            self.check_game_over(session)

            return

        if not self.can_walk(session, new):
            return

        session.player.position = new
        session.stats.steps += 1
        self.update_visibility(session)

        self.pickup_item(session)
        self.check_exit(session)

        if not session.is_finished:
            self.enemy_turn(session)
            self.update_effects(session)
            self.check_game_over(session)

    def can_walk(self, session: GameSession, pos: Position) -> bool:
        if pos.x < 0 or pos.y < 0:
            return False

        if pos.y >= session.current_level.height:
            return False

        if pos.x >= session.current_level.width:
            return False

        tile = session.current_level.tiles[pos.y][pos.x]

        if tile in {TileType.FLOOR, TileType.CORRIDOR, TileType.EXIT}:
            return True

        if tile == TileType.DOOR_RED:
            return "red" in session.player.backpack.keys

        if tile == TileType.DOOR_BLUE:
            return "blue" in session.player.backpack.keys

        if tile == TileType.DOOR_GREEN:
            return "green" in session.player.backpack.keys

        return False

    def enemy_at(self, session: GameSession, pos: Position):
        for enemy in session.current_level.enemies:
            if enemy.position == pos:
                return enemy

        return None

    def pickup_item(self, session: GameSession):
        item = session.current_level.items.get(session.player.position)

        if not item:
            return

        added = session.player.backpack.add(item)

        if added:
            del session.current_level.items[session.player.position]

    def check_exit(self, session: GameSession):
        if session.player.position != session.current_level.exit_position:
            return

        if session.level_index >= 21:
            session.is_finished = True
            session.is_victory = True
            return

        session.level_index += 1
        session.stats.reached_level = session.level_index
        self.update_balance_after_level(session)

        new_level = self.generator.generate(
            session.level_index,
            session.balance.difficulty_modifier,
        )
        start_room = next(room for room in new_level.rooms if room.is_start)

        session.current_level = new_level
        session.player.position = self.random_room_position(start_room)
        self.update_visibility(session)

    def enemy_turn(self, session: GameSession):
        for enemy in list(session.current_level.enemies):
            if not enemy.is_alive:
                continue

            if self.is_adjacent(enemy.position, session.player.position):
                hit, damage = enemy_attack(enemy, session.player)

                if hit:
                    session.stats.hits_taken += 1
                    session.stats.damage_taken += damage

                continue

            if enemy.type == EnemyType.GHOST:
                self.handle_ghost(session, enemy)
                continue

            if enemy.type == EnemyType.SNAKE_MAGE:
                self.handle_snake_mage(session, enemy)
                continue

            if enemy.type == EnemyType.OGRE:
                self.handle_ogre(session, enemy)
                continue

            self.move_enemy(session, enemy)

    def handle_ghost(self, session: GameSession, enemy):
        enemy.invisible = random.randint(1, 100) <= 35

        distance = self.distance(enemy.position, session.player.position)

        if distance <= enemy.hostility:
            self.move_enemy(session, enemy)
            return

        room = self.find_room_by_position(
            session.current_level,
            enemy.position,
        )

        if room and random.randint(1, 100) <= 45:
            new_pos = self.random_room_position(room)

            if (
                self.can_walk(session, new_pos)
                and not self.enemy_at(session, new_pos)
                and new_pos != session.player.position
            ):
                enemy.position = new_pos

    def handle_ogre(self, session: GameSession, enemy):
        distance = self.distance(enemy.position, session.player.position)

        if distance > enemy.hostility:
            self.random_enemy_step(session, enemy)
            return

        for _ in range(2):
            if self.is_adjacent(enemy.position, session.player.position):
                break

            moved = self.move_enemy(session, enemy)

            if not moved:
                break

    def handle_snake_mage(self, session: GameSession, enemy):
        distance = self.distance(enemy.position, session.player.position)

        if distance <= enemy.hostility:
            moved = self.move_enemy(session, enemy)

            if moved:
                return

        directions = DIAGONAL_DIRECTIONS[:]
        random.shuffle(directions)

        for dx, dy in directions:
            new_pos = Position(enemy.position.x + dx, enemy.position.y + dy)

            if (
                self.can_walk(session, new_pos)
                and not self.enemy_at(session, new_pos)
                and new_pos != session.player.position
            ):
                enemy.position = new_pos
                return

    def move_enemy(self, session: GameSession, enemy) -> bool:
        player = session.player
        distance = self.distance(enemy.position, player.position)

        if distance > enemy.hostility:
            return self.random_enemy_step(session, enemy)

        path = self.find_path(
            session,
            enemy.position,
            player.position,
        )

        if not path:
            return self.random_enemy_step(session, enemy)

        next_pos = path[0]

        if next_pos == player.position:
            return False

        if (
            self.can_walk(session, next_pos)
            and not self.enemy_at(session, next_pos)
        ):
            enemy.position = next_pos
            return True

        return False

    def random_enemy_step(self, session: GameSession, enemy) -> bool:
        directions = list(DIRECTIONS.values())
        random.shuffle(directions)

        for dx, dy in directions:
            new_pos = Position(enemy.position.x + dx, enemy.position.y + dy)

            if (
                self.can_walk(session, new_pos)
                and not self.enemy_at(session, new_pos)
                and new_pos != session.player.position
            ):
                enemy.position = new_pos
                return True

        return False

    def find_path(self, session: GameSession, start: Position, goal: Position):
        queue = deque([start])
        came_from = {start: None}

        while queue:
            current = queue.popleft()

            if current == goal:
                break

            for dx, dy in DIRECTIONS.values():
                next_pos = Position(current.x + dx, current.y + dy)

                if next_pos in came_from:
                    continue

                if not self.can_walk(session, next_pos):
                    continue

                enemy_on_cell = self.enemy_at(session, next_pos)

                if enemy_on_cell and next_pos != goal:
                    continue

                came_from[next_pos] = current
                queue.append(next_pos)

        if goal not in came_from:
            return []

        path = []
        current = goal

        while current != start:
            path.append(current)
            current = came_from[current]

        path.reverse()

        return path

    def find_room_by_position(self, level, position: Position):
        for room in level.rooms:
            if room.contains(position):
                return room

        return None

    def is_adjacent(self, a: Position, b: Position) -> bool:
        return abs(a.x - b.x) + abs(a.y - b.y) == 1

    def distance(self, a: Position, b: Position) -> int:
        return abs(a.x - b.x) + abs(a.y - b.y)

    def check_game_over(self, session: GameSession):
        if session.player.health <= 0:
            session.is_finished = True
            session.is_victory = False

    def update_effects(self, session: GameSession):
        player = session.player

        for effect in list(player.active_effects):
            effect.turns_left -= 1

            if effect.turns_left <= 0:
                player.strength -= effect.strength
                player.agility -= effect.agility
                player.max_health -= effect.max_health

                if player.health > player.max_health:
                    player.health = player.max_health

                if player.health <= 0:
                    player.health = 1

                player.active_effects.remove(effect)

    def use_food(self, session, index: int):
        foods = session.player.backpack.items.get(ItemType.FOOD, [])

        if not (0 <= index < len(foods)):
            return

        food = foods.pop(index)

        player = session.player
        player.health = min(
            player.max_health,
            player.health + food.health,
        )

        session.stats.eaten_food += 1

    def use_elixir(self, session, index: int):
        elixirs = session.player.backpack.items.get(ItemType.ELIXIR, [])

        if not (0 <= index < len(elixirs)):
            return

        elixir = elixirs.pop(index)
        player = session.player

        player.strength += elixir.strength
        player.agility += elixir.agility

        if elixir.max_health > 0:
            player.max_health += elixir.max_health
            player.health += elixir.max_health

        player.active_effects.append(
            ActiveEffect(
                strength=elixir.strength,
                agility=elixir.agility,
                max_health=elixir.max_health,
                turns_left=elixir.duration or 20,
            )
        )

        session.stats.used_elixirs += 1

    def use_scroll(self, session, index: int):
        scrolls = session.player.backpack.items.get(ItemType.SCROLL, [])

        if not (0 <= index < len(scrolls)):
            return

        scroll = scrolls.pop(index)
        player = session.player

        player.strength += scroll.strength
        player.agility += scroll.agility

        if scroll.max_health > 0:
            player.max_health += scroll.max_health
            player.health += scroll.max_health

        session.stats.used_scrolls += 1

    def equip_weapon(self, session, index: int):
        weapons = session.player.backpack.items.get(ItemType.WEAPON, [])

        if index == -1:
            session.player.weapon = None
            return

        if not (0 <= index < len(weapons)):
            return

        new_weapon = weapons[index]
        old_weapon = session.player.weapon

        if old_weapon:
            drop_pos = self.find_free_neighbor_cell(session)

            if drop_pos:
                session.current_level.items[drop_pos] = old_weapon

        session.player.weapon = new_weapon

    def find_free_neighbor_cell(self, session):
        player_pos = session.player.position

        for dx, dy in DIRECTIONS.values():
            pos = Position(player_pos.x + dx, player_pos.y + dy)

            if (
                self.can_walk(session, pos)
                and pos not in session.current_level.items
                and not self.enemy_at(session, pos)
            ):
                return pos

        return None

    def update_visibility(self, session):
        level = session.current_level
        player_pos = session.player.position

        level.visible.clear()
        level.visible.add(player_pos)
        level.explored.add(player_pos)

        current_room = self.find_room_by_position(level, player_pos)

        if current_room:
            level.explored_rooms.add(current_room.id)

            for y in range(current_room.y, current_room.y + current_room.height):
                for x in range(current_room.x, current_room.x + current_room.width):
                    pos = Position(x, y)
                    level.visible.add(pos)
                    level.explored.add(pos)

            self.reveal_connected_corridor_cells(level, player_pos)
            return

        self.reveal_corridor_visibility(level, player_pos)

    def reveal_connected_corridor_cells(self, level, player_pos: Position):
        for dx, dy in DIRECTIONS.values():
            near = Position(player_pos.x + dx, player_pos.y + dy)

            if not self.is_inside_level(level, near):
                continue

            tile = level.tiles[near.y][near.x]

            if tile == TileType.CORRIDOR:
                level.visible.add(near)
                level.explored.add(near)

    def reveal_corridor_visibility(self, level, player_pos: Position):
        radius = 8

        for dx, dy in DIRECTIONS.values():
            near = Position(player_pos.x + dx, player_pos.y + dy)

            if self.is_inside_level(level, near):
                level.visible.add(near)
                level.explored.add(near)

        for y in range(player_pos.y - radius, player_pos.y + radius + 1):
            for x in range(player_pos.x - radius, player_pos.x + radius + 1):
                pos = Position(x, y)

                if not self.is_inside_level(level, pos):
                    continue

                if self.has_line_of_sight(level, player_pos, pos):
                    level.visible.add(pos)
                    level.explored.add(pos)

    def has_line_of_sight(self, level, start: Position, end: Position) -> bool:
        for pos in self.bresenham_line(start, end):
            if not self.is_inside_level(level, pos):
                return False

            tile = level.tiles[pos.y][pos.x]

            if tile == TileType.WALL and pos != end:
                return False

        return True

    def bresenham_line(self, start: Position, end: Position):
        x0, y0 = start.x, start.y
        x1, y1 = end.x, end.y

        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)

        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1

        err = dx + dy

        points = []

        while True:
            points.append(Position(x0, y0))

            if x0 == x1 and y0 == y1:
                break

            e2 = 2 * err

            if e2 >= dy:
                err += dy
                x0 += sx

            if e2 <= dx:
                err += dx
                y0 += sy

        return points

    def is_inside_level(self, level, pos: Position) -> bool:
        return (
            0 <= pos.x < level.width
            and 0 <= pos.y < level.height
        )

    def update_balance_after_level(self, session: GameSession):
        player = session.player

        health_percent = int((player.health / player.max_health) * 100)

        session.balance.last_level_health_percent = health_percent

        if health_percent >= 80 and session.stats.hits_taken <= 3:
            session.balance.difficulty_modifier += 1

        elif health_percent <= 35 or session.stats.hits_taken >= 10:
            session.balance.difficulty_modifier -= 1

        session.balance.difficulty_modifier = max(
            -3,
            min(5, session.balance.difficulty_modifier),
        )

        session.stats.levels_completed += 1

    def enemy_near_player(self, session):
        player_pos = session.player.position

        for enemy in session.current_level.enemies:
            if self.distance(player_pos, enemy.position) <= 1:
                return enemy

        return None