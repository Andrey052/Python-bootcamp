import curses

from domain.enums import TileType, ItemType, EnemyType
from presentation.symbols import ENEMY_CHARS, ITEM_CHARS


class Color:
    DEFAULT = 0
    ZOMBIE = 1
    VAMPIRE = 2
    GHOST = 3
    OGRE = 4
    ITEM = 5
    PLAYER = 6
    EXPLORED = 7

ENEMY_NAMES = {
    EnemyType.ZOMBIE: "Zombie",
    EnemyType.VAMPIRE: "Vampire",
    EnemyType.GHOST: "Ghost",
    EnemyType.OGRE: "Ogre",
    EnemyType.SNAKE_MAGE: "Snake Mage",
    EnemyType.MIMIC: "Mimic",
}

class Renderer:
    def setup_colors(self):
        if not curses.has_colors():
            return

        curses.start_color()
        curses.use_default_colors()

        curses.init_pair(Color.ZOMBIE, curses.COLOR_GREEN, -1)
        curses.init_pair(Color.VAMPIRE, curses.COLOR_RED, -1)
        curses.init_pair(Color.GHOST, curses.COLOR_WHITE, -1)
        curses.init_pair(Color.OGRE, curses.COLOR_YELLOW, -1)
        curses.init_pair(Color.ITEM, curses.COLOR_CYAN, -1)
        curses.init_pair(Color.PLAYER, curses.COLOR_MAGENTA, -1)
        curses.init_pair(Color.EXPLORED, curses.COLOR_BLUE, -1)

    def render(self, stdscr, session):
        stdscr.clear()

        level = session.current_level
        max_y, max_x = stdscr.getmaxyx()

        for y, row in enumerate(level.tiles):
            if y >= max_y - 3:
                break

            for x, tile in enumerate(row):
                if x >= max_x:
                    break

                pos = session.player.position.__class__(x, y)

                if pos in level.visible:
                    self.safe_addch(stdscr, y, x, tile.value)


                elif pos in level.explored:

                    if tile == TileType.WALL:

                        self.safe_addch(stdscr, y, x, "#", Color.EXPLORED)


                    elif tile == TileType.CORRIDOR:

                        self.safe_addch(stdscr, y, x, "+", Color.EXPLORED)


                    elif tile == TileType.EXIT:

                        self.safe_addch(stdscr, y, x, ">", Color.EXPLORED)


                    elif tile == TileType.FLOOR:

                        self.safe_addch(stdscr, y, x, ".", Color.EXPLORED)


                    else:

                        self.safe_addch(stdscr, y, x, " ")

        for pos, item in level.items.items():
            if pos not in level.visible:
                continue

            if pos.y < max_y - 3 and pos.x < max_x:
                self.safe_addch(
                    stdscr,
                    pos.y,
                    pos.x,
                    ITEM_CHARS[item.type],
                    Color.ITEM,
                )

        for enemy in level.enemies:
            if enemy.position not in level.visible:
                continue

            if enemy.type == EnemyType.GHOST and enemy.invisible:
                continue

            if enemy.position.y < max_y - 3 and enemy.position.x < max_x:
                self.safe_addch(
                    stdscr,
                    enemy.position.y,
                    enemy.position.x,
                    ENEMY_CHARS[enemy.type],
                    self.enemy_color(enemy.type),
                )

        player = session.player

        if player.position.y < max_y - 3 and player.position.x < max_x:
            self.safe_addch(
                stdscr,
                player.position.y,
                player.position.x,
                "@",
                Color.PLAYER,
            )

        self.render_ui(stdscr, session)
        stdscr.refresh()

    def enemy_color(self, enemy_type):
        if enemy_type == EnemyType.ZOMBIE:
            return Color.ZOMBIE

        if enemy_type == EnemyType.VAMPIRE:
            return Color.VAMPIRE

        if enemy_type == EnemyType.OGRE:
            return Color.OGRE

        return Color.GHOST

    def render_ui(self, stdscr, session):
        max_y, max_x = stdscr.getmaxyx()
        p = session.player

        y = min(session.current_level.height + 1, max_y - 2)

        status = (
            f"HP: {p.health}/{p.max_health} "
            f"STR: {p.strength} "
            f"AGI: {p.agility} "
            f"LVL: {session.level_index} "
            f"$: {p.backpack.treasures} "
            f"TAB: 3D "
            f"R: records "
            f"Q: quit"
        )

        self.safe_addstr(stdscr, y, 0, status)

        weapon_text = (
            f"Weapon: {p.weapon.subtype} +{p.weapon.strength}"
            if p.weapon
            else "Weapon: none"
        )

        if y + 1 < max_y:
            self.safe_addstr(stdscr, y + 1, 0, weapon_text)

        near_enemies = self.get_near_enemies(session)

        line = y + 2

        for enemy in near_enemies:
            if line >= max_y:
                break

            enemy_text = (
                f"Enemy: {ENEMY_NAMES[enemy.type]} | "
                f"HP {enemy.health}/{enemy.max_health} | "
                f"STR {enemy.strength} | "
                f"AGI {enemy.agility} | "
                f"Hostility {enemy.hostility}"
            )

            self.safe_addstr(stdscr, line, 0, enemy_text)

            line += 1

    def safe_addch(self, stdscr, y, x, ch, color=Color.DEFAULT):
        max_y, max_x = stdscr.getmaxyx()

        if 0 <= y < max_y and 0 <= x < max_x:
            try:
                if curses.has_colors() and color != Color.DEFAULT:
                    stdscr.addch(y, x, ch, curses.color_pair(color))
                else:
                    stdscr.addch(y, x, ch)
            except curses.error:
                pass

    def safe_addstr(self, stdscr, y, x, text, color=Color.DEFAULT):
        max_y, max_x = stdscr.getmaxyx()

        if 0 <= y < max_y and 0 <= x < max_x:
            try:
                text = text[:max_x - x - 1]

                if curses.has_colors() and color != Color.DEFAULT:
                    stdscr.addstr(y, x, text, curses.color_pair(color))
                else:
                    stdscr.addstr(y, x, text)
            except curses.error:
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