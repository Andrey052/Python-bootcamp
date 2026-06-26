import math

from domain.enums import TileType, EnemyType
from presentation.symbols import ENEMY_CHARS, ITEM_CHARS


class Renderer3D:
    def __init__(self):
        self.fov = math.pi / 3
        self.max_depth = 20
        self.wall_chars = ["█", "▓", "▒", "░", "."]

    def render(self, stdscr, session):
        stdscr.clear()

        max_y, max_x = stdscr.getmaxyx()

        screen_w = max_x
        screen_h = max_y - 5

        if screen_h <= 5 or screen_w <= 20:
            self.safe_addstr(stdscr, 0, 0, "Terminal too small for 3D mode")
            stdscr.refresh()
            return

        player = session.player
        level = session.current_level

        depth_buffer = [self.max_depth for _ in range(screen_w)]

        for column in range(screen_w):
            ray_angle = (
                session.player_angle
                - self.fov / 2
                + self.fov * column / screen_w
            )

            distance, _ = self.cast_ray(
                level,
                player.position,
                ray_angle,
            )

            corrected_distance = distance * math.cos(
                ray_angle - session.player_angle
            )
            corrected_distance = max(corrected_distance, 0.0001)

            depth_buffer[column] = corrected_distance

            wall_height = int(screen_h / corrected_distance)
            wall_height = min(screen_h, wall_height)

            ceiling = max(0, screen_h // 2 - wall_height // 2)
            floor = min(screen_h - 1, screen_h // 2 + wall_height // 2)

            wall_char = self.get_wall_char(corrected_distance)

            for y in range(screen_h):
                if y < ceiling:
                    draw_char = " "
                elif ceiling <= y <= floor:
                    draw_char = wall_char
                else:
                    draw_char = "."

                self.safe_addch(stdscr, y, column, draw_char)

        self.render_items_3d(stdscr, session, screen_w, screen_h, depth_buffer)
        self.render_enemies_3d(stdscr, session, screen_w, screen_h, depth_buffer)

        self.render_minimap(stdscr, session, 2, 2)
        self.render_ui(stdscr, session, screen_h + 1)

        stdscr.refresh()

    def cast_ray(self, level, start_pos, angle):
        step = 0.05
        distance = 0.1

        while distance < self.max_depth:
            x = int(start_pos.x + math.cos(angle) * distance)
            y = int(start_pos.y + math.sin(angle) * distance)

            if x < 0 or y < 0 or x >= level.width or y >= level.height:
                return distance, TileType.WALL

            tile = level.tiles[y][x]

            if tile in {
                TileType.WALL,
                TileType.DOOR_RED,
                TileType.DOOR_BLUE,
                TileType.DOOR_GREEN,
            }:
                return distance, tile

            distance += step

        return self.max_depth, TileType.EMPTY

    def render_items_3d(self, stdscr, session, screen_w, screen_h, depth_buffer):
        player = session.player

        visible_items = []

        for item_pos, item in session.current_level.items.items():
            dx = item_pos.x - player.position.x
            dy = item_pos.y - player.position.y

            distance = math.sqrt(dx * dx + dy * dy)

            if distance <= 0.1 or distance > self.max_depth:
                continue

            angle_to_item = math.atan2(dy, dx)
            relative_angle = self.normalize_angle(
                angle_to_item - session.player_angle
            )

            if abs(relative_angle) > self.fov / 2:
                continue

            corrected_distance = distance * math.cos(relative_angle)
            corrected_distance = max(corrected_distance, 0.0001)

            screen_x = int(
                (relative_angle + self.fov / 2)
                / self.fov
                * screen_w
            )

            if screen_x < 0 or screen_x >= screen_w:
                continue

            if corrected_distance >= depth_buffer[screen_x]:
                continue

            visible_items.append(
                (
                    corrected_distance,
                    screen_x,
                    item,
                )
            )

        visible_items.sort(reverse=True, key=lambda data: data[0])

        for distance, screen_x, item in visible_items:
            sprite_height = max(1, int(screen_h / distance / 2))
            sprite_width = max(1, sprite_height)

            center_y = screen_h // 2 + sprite_height // 2

            top = max(0, center_y - sprite_height // 2)
            bottom = min(screen_h - 1, center_y + sprite_height // 2)

            left = max(0, screen_x - sprite_width // 2)
            right = min(screen_w - 1, screen_x + sprite_width // 2)

            char = ITEM_CHARS.get(item.type, "?")

            for x in range(left, right + 1):
                if distance >= depth_buffer[x]:
                    continue

                for y in range(top, bottom + 1):
                    self.safe_addch(stdscr, y, x, char)

    def render_enemies_3d(self, stdscr, session, screen_w, screen_h, depth_buffer):
        player = session.player

        visible_enemies = []

        for enemy in session.current_level.enemies:
            if enemy.type == EnemyType.GHOST and enemy.invisible:
                continue

            dx = enemy.position.x - player.position.x
            dy = enemy.position.y - player.position.y

            distance = math.sqrt(dx * dx + dy * dy)

            if distance <= 0.1 or distance > self.max_depth:
                continue

            angle_to_enemy = math.atan2(dy, dx)
            relative_angle = self.normalize_angle(
                angle_to_enemy - session.player_angle
            )

            if abs(relative_angle) > self.fov / 2:
                continue

            corrected_distance = distance * math.cos(relative_angle)
            corrected_distance = max(corrected_distance, 0.0001)

            screen_x = int(
                (relative_angle + self.fov / 2)
                / self.fov
                * screen_w
            )

            if screen_x < 0 or screen_x >= screen_w:
                continue

            if corrected_distance >= depth_buffer[screen_x]:
                continue

            visible_enemies.append(
                (
                    corrected_distance,
                    screen_x,
                    enemy,
                )
            )

        visible_enemies.sort(reverse=True, key=lambda data: data[0])

        for distance, screen_x, enemy in visible_enemies:
            sprite_height = max(1, int(screen_h / distance))
            sprite_width = max(1, sprite_height // 2)

            center_y = screen_h // 2
            top = max(0, center_y - sprite_height // 2)
            bottom = min(screen_h - 1, center_y + sprite_height // 2)

            left = max(0, screen_x - sprite_width // 2)
            right = min(screen_w - 1, screen_x + sprite_width // 2)

            char = ENEMY_CHARS[enemy.type]

            for x in range(left, right + 1):
                if distance >= depth_buffer[x]:
                    continue

                for y in range(top, bottom + 1):
                    self.safe_addch(stdscr, y, x, char)

    def normalize_angle(self, angle):
        while angle > math.pi:
            angle -= 2 * math.pi

        while angle < -math.pi:
            angle += 2 * math.pi

        return angle

    def get_wall_char(self, distance):
        if distance < 3:
            return self.wall_chars[0]
        if distance < 6:
            return self.wall_chars[1]
        if distance < 9:
            return self.wall_chars[2]
        if distance < 13:
            return self.wall_chars[3]

        return self.wall_chars[4]

    def render_minimap(self, stdscr, session, offset_y, offset_x):
        level = session.current_level
        player = session.player

        map_w = 31
        map_h = 15

        half_w = map_w // 2
        half_h = map_h // 2

        # рамка
        for x in range(map_w + 2):
            self.safe_addch(stdscr, offset_y, offset_x + x, "-")
            self.safe_addch(stdscr, offset_y + map_h + 1, offset_x + x, "-")

        for y in range(map_h + 2):
            self.safe_addch(stdscr, offset_y + y, offset_x, "|")
            self.safe_addch(stdscr, offset_y + y, offset_x + map_w + 1, "|")

        self.safe_addch(stdscr, offset_y, offset_x, "+")
        self.safe_addch(stdscr, offset_y, offset_x + map_w + 1, "+")
        self.safe_addch(stdscr, offset_y + map_h + 1, offset_x, "+")
        self.safe_addch(stdscr, offset_y + map_h + 1, offset_x + map_w + 1, "+")

        for sy in range(map_h):
            for sx in range(map_w):
                world_x = player.position.x + sx - half_w
                world_y = player.position.y + sy - half_h

                draw_x = offset_x + 1 + sx
                draw_y = offset_y + 1 + sy

                if world_x < 0 or world_y < 0 or world_x >= level.width or world_y >= level.height:
                    ch = " "
                else:
                    tile = level.tiles[world_y][world_x]

                    if tile == TileType.WALL:
                        ch = "#"
                    elif tile == TileType.FLOOR:
                        ch = "."
                    elif tile == TileType.CORRIDOR:
                        ch = "+"
                    elif tile == TileType.EXIT:
                        ch = ">"
                    elif tile == TileType.DOOR_RED:
                        ch = "R"
                    elif tile == TileType.DOOR_BLUE:
                        ch = "B"
                    elif tile == TileType.DOOR_GREEN:
                        ch = "G"
                    else:
                        ch = " "

                self.safe_addch(stdscr, draw_y, draw_x, ch)

        # предметы
        for item_pos, item in level.items.items():
            sx = item_pos.x - player.position.x + half_w
            sy = item_pos.y - player.position.y + half_h

            if 0 <= sx < map_w and 0 <= sy < map_h:
                self.safe_addch(
                    stdscr,
                    offset_y + 1 + sy,
                    offset_x + 1 + sx,
                    ITEM_CHARS.get(item.type, "?"),
                )

        # враги
        for enemy in level.enemies:
            if enemy.type == EnemyType.GHOST and enemy.invisible:
                continue

            sx = enemy.position.x - player.position.x + half_w
            sy = enemy.position.y - player.position.y + half_h

            if 0 <= sx < map_w and 0 <= sy < map_h:
                self.safe_addch(
                    stdscr,
                    offset_y + 1 + sy,
                    offset_x + 1 + sx,
                    ENEMY_CHARS[enemy.type],
                )

        # игрок всегда в центре
        self.safe_addch(
            stdscr,
            offset_y + 1 + half_h,
            offset_x + 1 + half_w,
            "@",
        )

        # направление взгляда игрока
        dx = round(math.cos(session.player_angle))
        dy = round(math.sin(session.player_angle))

        look_x = half_w + dx
        look_y = half_h + dy

        if 0 <= look_x < map_w and 0 <= look_y < map_h:
            self.safe_addch(
                stdscr,
                offset_y + 1 + look_y,
                offset_x + 1 + look_x,
                "^",
            )

    def render_ui(self, stdscr, session, y):
        p = session.player

        text = (
            f"3D MODE | "
            f"HP {p.health}/{p.max_health} | "
            f"STR {p.strength} | "
            f"AGI {p.agility} | "
            f"LVL {session.level_index} | "
            f"$ {p.backpack.treasures} | "
            f"TAB 2D/3D | Q exit"
        )

        self.safe_addstr(stdscr, y, 0, text)

        near_enemies = self.get_near_enemies(session)

        line = y + 1

        for enemy in near_enemies:
            enemy_text = (
                f"Enemy: {ENEMY_CHARS[enemy.type]} | "
                f"HP {enemy.health}/{enemy.max_health} | "
                f"STR {enemy.strength} | "
                f"AGI {enemy.agility}"
            )

            self.safe_addstr(stdscr, line, 0, enemy_text)

            line += 1

    def safe_addch(self, stdscr, y, x, ch):
        max_y, max_x = stdscr.getmaxyx()

        if 0 <= y < max_y and 0 <= x < max_x:
            try:
                stdscr.addch(y, x, ch)
            except Exception:
                pass

    def safe_addstr(self, stdscr, y, x, text):
        max_y, max_x = stdscr.getmaxyx()

        if 0 <= y < max_y and 0 <= x < max_x:
            try:
                stdscr.addstr(y, x, text[:max_x - x - 1])
            except Exception:
                pass

    def get_near_enemies(self, session):
        player_pos = session.player.position
        enemies = []

        for enemy in session.current_level.enemies:
            distance = (
                    abs(player_pos.x - enemy.position.x)
                    + abs(player_pos.y - enemy.position.y)
            )

            if distance <= 1:
                enemies.append(enemy)

        return enemies