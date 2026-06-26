import random
from collections import deque

from .models import Level, Room, Corridor, Position, Enemy, Item
from .enums import TileType, EnemyType, ItemType, KeyColor


DOOR_BY_COLOR = {
    KeyColor.RED.value: TileType.DOOR_RED,
    KeyColor.BLUE.value: TileType.DOOR_BLUE,
    KeyColor.GREEN.value: TileType.DOOR_GREEN,
}


class LevelGenerator:
    def __init__(self, width: int = 80, height: int = 20):
        self.width = width
        self.height = height

    def generate(self, level_index: int, difficulty_modifier: int = 0) -> Level:
        for _ in range(100):
            tiles = [
                [TileType.EMPTY for _ in range(self.width)]
                for _ in range(self.height)
            ]

            rooms = self._generate_rooms()
            self._draw_rooms(tiles, rooms)

            corridors = self._connect_rooms(tiles, rooms)

            start_room, exit_room = random.sample(rooms, 2)
            start_room.is_start = True
            exit_room.is_exit = True

            exit_pos = exit_room.center()
            tiles[exit_pos.y][exit_pos.x] = TileType.EXIT

            door_keys = self._place_doors_and_keys_safe(
                tiles,
                rooms,
                corridors,
                start_room,
                level_index,
            )

            if not self._is_graph_connected(rooms, corridors):
                continue

            if not self._is_level_solvable(tiles, start_room.center(), exit_pos):
                continue

            level = Level(
                index=level_index,
                width=self.width,
                height=self.height,
                tiles=tiles,
                rooms=rooms,
                corridors=corridors,
                exit_position=exit_pos,
            )

            for key_pos, key_item in door_keys:
                level.items[key_pos] = key_item

            self._spawn_enemies(level, start_room, difficulty_modifier)
            self._spawn_items(level, start_room, difficulty_modifier)

            return level

        raise RuntimeError("Failed to generate valid level")

    def _generate_rooms(self) -> list[Room]:
        rooms = []
        section_w = self.width // 3
        section_h = self.height // 3

        room_id = 0

        for gy in range(3):
            for gx in range(3):
                max_w = section_w - 4
                max_h = section_h - 3

                w = random.randint(6, max(6, max_w))
                h = random.randint(4, max(4, max_h))

                x = gx * section_w + random.randint(
                    1,
                    max(1, section_w - w - 1),
                )
                y = gy * section_h + random.randint(
                    1,
                    max(1, section_h - h - 1),
                )

                rooms.append(Room(room_id, x, y, w, h))
                room_id += 1

        return rooms

    def _draw_rooms(self, tiles, rooms):
        for room in rooms:
            for y in range(room.y, room.y + room.height):
                for x in range(room.x, room.x + room.width):
                    if (
                        y in (room.y, room.y + room.height - 1)
                        or x in (room.x, room.x + room.width - 1)
                    ):
                        tiles[y][x] = TileType.WALL
                    else:
                        tiles[y][x] = TileType.FLOOR

    def _connect_rooms(self, tiles, rooms) -> list[Corridor]:
        corridors = []

        shuffled = rooms[:]
        random.shuffle(shuffled)

        for a, b in zip(shuffled, shuffled[1:]):
            points = self._draw_corridor(tiles, a.center(), b.center())

            corridors.append(
                Corridor(
                    start_room_id=a.id,
                    end_room_id=b.id,
                    points=points,
                )
            )

        return corridors

    def _draw_corridor(self, tiles, a: Position, b: Position) -> list[Position]:
        points = []
        x, y = a.x, a.y

        while x != b.x:
            pos = Position(x, y)
            points.append(pos)
            tiles[y][x] = TileType.CORRIDOR
            x += 1 if b.x > x else -1

        while y != b.y:
            pos = Position(x, y)
            points.append(pos)
            tiles[y][x] = TileType.CORRIDOR
            y += 1 if b.y > y else -1

        pos = Position(x, y)
        points.append(pos)
        tiles[y][x] = TileType.CORRIDOR

        return points

    def _place_doors_and_keys_safe(
        self,
        tiles,
        rooms,
        corridors,
        start_room,
        level_index,
    ):
        if level_index < 1:
            return []

        colors = [
            KeyColor.RED.value,
            KeyColor.BLUE.value,
            KeyColor.GREEN.value,
        ]

        door_count = min(3, 1 + level_index // 7)
        available_corridors = [
            corridor
            for corridor in corridors
            if len(corridor.points) > 4
        ]

        random.shuffle(available_corridors)

        placed_keys = []

        for i in range(min(door_count, len(available_corridors))):
            color = colors[i]
            corridor = available_corridors[i]
            door_pos = corridor.points[len(corridor.points) // 2]

            old_tile = tiles[door_pos.y][door_pos.x]
            tiles[door_pos.y][door_pos.x] = DOOR_BY_COLOR[color]

            reachable = self._reachable_without_doors(
                tiles,
                start_room.center(),
            )

            possible_key_positions = [
                pos
                for pos in reachable
                if tiles[pos.y][pos.x] == TileType.FLOOR
                and pos != start_room.center()
            ]

            if not possible_key_positions:
                tiles[door_pos.y][door_pos.x] = old_tile
                continue

            key_pos = random.choice(possible_key_positions)

            placed_keys.append(
                (
                    key_pos,
                    Item(
                        ItemType.KEY,
                        subtype=f"{color} key",
                        key_color=color,
                    ),
                )
            )

        return placed_keys

    def _reachable_without_doors(self, tiles, start: Position) -> set[Position]:
        queue = deque([start])
        visited = {start}

        while queue:
            current = queue.popleft()

            for dx, dy in [(0, -1), (0, 1), (-1, 0), (1, 0)]:
                next_pos = Position(current.x + dx, current.y + dy)

                if next_pos in visited:
                    continue

                if not self._inside(next_pos):
                    continue

                tile = tiles[next_pos.y][next_pos.x]

                if tile not in {
                    TileType.FLOOR,
                    TileType.CORRIDOR,
                    TileType.EXIT,
                }:
                    continue

                visited.add(next_pos)
                queue.append(next_pos)

        return visited

    def _is_level_solvable(
        self,
        tiles,
        start: Position,
        exit_pos: Position,
    ) -> bool:
        keys = set()
        queue = deque([start])
        visited = {start}

        while queue:
            current = queue.popleft()

            if current == exit_pos:
                return True

            for dx, dy in [(0, -1), (0, 1), (-1, 0), (1, 0)]:
                next_pos = Position(current.x + dx, current.y + dy)

                if next_pos in visited:
                    continue

                if not self._inside(next_pos):
                    continue

                tile = tiles[next_pos.y][next_pos.x]

                if tile == TileType.WALL or tile == TileType.EMPTY:
                    continue

                if tile == TileType.DOOR_RED and KeyColor.RED.value not in keys:
                    continue

                if tile == TileType.DOOR_BLUE and KeyColor.BLUE.value not in keys:
                    continue

                if tile == TileType.DOOR_GREEN and KeyColor.GREEN.value not in keys:
                    continue

                visited.add(next_pos)
                queue.append(next_pos)

        return False

    def _inside(self, pos: Position) -> bool:
        return 0 <= pos.x < self.width and 0 <= pos.y < self.height

    def _is_graph_connected(
        self,
        rooms: list[Room],
        corridors: list[Corridor],
    ) -> bool:
        if not rooms:
            return False

        graph = {room.id: set() for room in rooms}

        for corridor in corridors:
            graph[corridor.start_room_id].add(corridor.end_room_id)
            graph[corridor.end_room_id].add(corridor.start_room_id)

        visited = set()
        queue = deque([rooms[0].id])

        while queue:
            current = queue.popleft()

            if current in visited:
                continue

            visited.add(current)

            for neighbor in graph[current]:
                if neighbor not in visited:
                    queue.append(neighbor)

        return len(visited) == len(rooms)

    def _spawn_enemies(self, level: Level, start_room: Room, difficulty_modifier: int):
        count = min(
            3 + level.index + difficulty_modifier,
            24,
        )

        count = max(1, count)

        enemy_pool = [
            EnemyType.ZOMBIE,
            EnemyType.VAMPIRE,
            EnemyType.GHOST,
            EnemyType.OGRE,
            EnemyType.SNAKE_MAGE,
            EnemyType.MIMIC,
        ]

        allowed_rooms = [r for r in level.rooms if r.id != start_room.id]

        for _ in range(count):
            room = random.choice(allowed_rooms)
            pos = self._random_floor_position(room)

            enemy_type = random.choice(enemy_pool)
            enemy = self._create_enemy(
                enemy_type,
                pos,
                level.index + difficulty_modifier,
            )

            level.enemies.append(enemy)

    def _create_enemy(
        self,
        enemy_type: EnemyType,
        pos: Position,
        depth: int,
    ) -> Enemy:
        bonus = depth // 3

        stats = {
            EnemyType.ZOMBIE: (24, 3, 6, 5),
            EnemyType.VAMPIRE: (22, 9, 6, 9),
            EnemyType.GHOST: (12, 10, 3, 4),
            EnemyType.OGRE: (35, 2, 12, 5),
            EnemyType.SNAKE_MAGE: (18, 12, 5, 10),
            EnemyType.MIMIC: (26, 9, 3, 3),
        }

        hp, agi, strength, hostility = stats[enemy_type]

        return Enemy(
            type=enemy_type,
            position=pos,
            max_health=hp + bonus * 3,
            health=hp + bonus * 3,
            agility=agi + bonus,
            strength=strength + bonus,
            hostility=hostility,
            first_hit_missed=enemy_type == EnemyType.VAMPIRE,
        )

    def _spawn_items(self, level: Level, start_room: Room, difficulty_modifier: int):
        useful_count = max(
            1,
            8 - level.index // 3 - difficulty_modifier,
        )

        if difficulty_modifier < 0:
            useful_count += abs(difficulty_modifier) * 2
        allowed_rooms = [r for r in level.rooms if r.id != start_room.id]

        for _ in range(useful_count):
            room = random.choice(allowed_rooms)
            pos = self._random_floor_position(room)

            if pos in level.items:
                continue

            item = random.choice(
                [
                    Item(ItemType.FOOD, subtype="apple", health=8),
                    Item(
                        ItemType.ELIXIR,
                        subtype="strength",
                        strength=3,
                        duration=20,
                    ),
                    Item(
                        ItemType.ELIXIR,
                        subtype="agility",
                        agility=3,
                        duration=20,
                    ),
                    Item(
                        ItemType.SCROLL,
                        subtype="agility",
                        agility=1,
                    ),
                    Item(
                        ItemType.SCROLL,
                        subtype="strength",
                        strength=1,
                    ),
                    Item(
                        ItemType.WEAPON,
                        subtype="sword",
                        strength=4,
                    ),
                ]
            )

            level.items[pos] = item

    def _random_floor_position(self, room: Room) -> Position:
        return Position(
            random.randint(room.x + 1, room.x + room.width - 2),
            random.randint(room.y + 1, room.y + room.height - 2),
        )