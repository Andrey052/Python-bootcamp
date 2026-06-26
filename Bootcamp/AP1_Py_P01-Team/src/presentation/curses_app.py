import curses
import math

from domain.game import GameService
from domain.enums import ItemType
from presentation.renderer import Renderer
from presentation.renderer_3d import Renderer3D
from datalayer.save_repository import SaveRepository


class CursesApp:
    def __init__(self):
        self.game = GameService()
        self.renderer = Renderer()
        self.renderer_3d = Renderer3D()
        self.repository = SaveRepository()

    def run(self, stdscr):
        curses.curs_set(0)
        stdscr.nodelay(False)
        stdscr.keypad(True)
        self.renderer.setup_colors()

        session = self.show_menu(stdscr)

        if session is None:
            return

        while not session.is_finished:
            if session.view_mode == "2d":
                self.renderer.render(stdscr, session)
            else:
                self.renderer_3d.render(stdscr, session)

            key = stdscr.getkey().lower()

            if key == "\t":
                session.view_mode = (
                    "3d"
                    if session.view_mode == "2d"
                    else "2d"
                )

            elif session.view_mode == "3d":
                self.handle_3d_input(session, key)
                self.repository.save_session(session)

            elif key in {"w", "a", "s", "d"}:
                self.game.move_player(session, key)
                self.repository.save_session(session)

            elif key == "j":
                self.handle_food(stdscr, session)

            elif key == "k":
                self.handle_elixir(stdscr, session)

            elif key == "e":
                self.handle_scroll(stdscr, session)

            elif key == "h":
                self.handle_weapon(stdscr, session)

            elif key == "q":
                break

            elif key == "r":
                self.show_records(stdscr)

        self.repository.add_record(session)
        self.show_game_over(stdscr, session)

    def handle_3d_input(self, session, key):
        turn_speed = 0.25

        if key == "a":
            session.player_angle -= turn_speed

        elif key == "d":
            session.player_angle += turn_speed

        elif key == "w":
            direction = self.angle_to_direction(session.player_angle)
            self.game.move_player(session, direction)

        elif key == "s":
            direction = self.angle_to_direction(session.player_angle + math.pi)
            self.game.move_player(session, direction)

        elif key == "q":
            session.is_finished = True

    def angle_to_direction(self, angle):
        x = math.cos(angle)
        y = math.sin(angle)

        if abs(x) > abs(y):
            return "d" if x > 0 else "a"

        return "s" if y > 0 else "w"

    def show_menu(self, stdscr):
        while True:
            stdscr.clear()

            stdscr.addstr(2, 0, "1 - New Game")
            stdscr.addstr(3, 0, "2 - Records")
            stdscr.addstr(4, 0, "3 - Continue")
            stdscr.addstr(5, 0, "4 - Help")
            stdscr.addstr(6, 0, "Q - Exit")

            stdscr.refresh()

            key = stdscr.getkey().lower()

            if key == "1":
                return self.game.new_game()

            if key == "2":
                self.show_records(stdscr)

            if key == "3":
                return self.continue_game(stdscr)

            elif key == "4":
                self.show_help(stdscr)

            if key == "q":
                return None

    def continue_game(self, stdscr):
        session = self.repository.load_session()

        if session is None:
            stdscr.clear()
            stdscr.addstr(2, 2, "Save not found.")
            stdscr.addstr(4, 2, "Press any key...")
            stdscr.refresh()
            stdscr.getch()
            return self.game.new_game()

        return session

    def show_records(self, stdscr):
        records = self.repository.load_records()

        stdscr.clear()
        stdscr.addstr(1, 2, "RECORDS")

        if not records:
            stdscr.addstr(3, 2, "No records yet.")
        else:
            for i, record in enumerate(records[:10], start=1):
                line = (
                    f"{i}. "
                    f"$ {record['treasures']} | "
                    f"lvl {record['level']} | "
                    f"kills {record['kills']} | "
                    f"steps {record['steps']} | "
                    f"dealt {record['hits_dealt']} | "
                    f"taken {record['hits_taken']}"
                )
                self.safe_addstr(stdscr, i + 2, 2, line)

        stdscr.addstr(15, 2, "Press any key...")
        stdscr.refresh()
        stdscr.getch()

    def show_game_over(self, stdscr, session):
        stdscr.clear()

        if session.is_victory:
            stdscr.addstr(2, 2, "Victory!")
        else:
            stdscr.addstr(2, 2, "Game over!")

        stdscr.addstr(4, 2, f"Treasures: {session.stats.treasures}")
        stdscr.addstr(5, 2, f"Reached level: {session.stats.reached_level}")
        stdscr.addstr(6, 2, f"Killed enemies: {session.stats.killed_enemies}")
        stdscr.addstr(8, 2, "Press any key...")

        stdscr.refresh()
        stdscr.getch()

    def handle_food(self, stdscr, session):
        foods = session.player.backpack.items.get(ItemType.FOOD, [])

        if not foods:
            return

        index = self.choose_item(stdscr, foods, "FOOD")

        if index is not None:
            self.game.use_food(session, index)
            self.repository.save_session(session)

    def handle_elixir(self, stdscr, session):
        elixirs = session.player.backpack.items.get(ItemType.ELIXIR, [])

        if not elixirs:
            return

        index = self.choose_item(stdscr, elixirs, "ELIXIRS")

        if index is not None:
            self.game.use_elixir(session, index)
            self.repository.save_session(session)

    def handle_scroll(self, stdscr, session):
        scrolls = session.player.backpack.items.get(ItemType.SCROLL, [])

        if not scrolls:
            return

        index = self.choose_item(stdscr, scrolls, "SCROLLS")

        if index is not None:
            self.game.use_scroll(session, index)
            self.repository.save_session(session)

    def handle_weapon(self, stdscr, session):
        weapons = session.player.backpack.items.get(ItemType.WEAPON, [])

        if not weapons:
            return

        index = self.choose_item(
            stdscr,
            weapons,
            "WEAPONS",
            allow_zero=True,
        )

        if index is not None:
            self.game.equip_weapon(session, index)
            self.repository.save_session(session)

    def choose_item(self, stdscr, items, title, allow_zero=False):
        stdscr.clear()

        stdscr.addstr(1, 2, title)

        if allow_zero:
            stdscr.addstr(3, 4, "0. Remove weapon")

        start_y = 5 if allow_zero else 3

        for i, item in enumerate(items, start=1):
            text = f"{i}. {item.subtype or item.type.value}"

            if item.health:
                text += f" hp+{item.health}"

            if item.strength:
                text += f" str+{item.strength}"

            if item.agility:
                text += f" agi+{item.agility}"

            if item.max_health:
                text += f" maxhp+{item.max_health}"

            self.safe_addstr(stdscr, start_y + i, 4, text)

        self.safe_addstr(
            stdscr,
            start_y + len(items) + 3,
            2,
            "Choose item...",
        )

        stdscr.refresh()

        key = stdscr.getkey()

        if allow_zero and key == "0":
            return -1

        if key.isdigit():
            index = int(key) - 1

            if 0 <= index < len(items):
                return index

        return None

    def safe_addstr(self, stdscr, y, x, text):
        max_y, max_x = stdscr.getmaxyx()

        if 0 <= y < max_y and 0 <= x < max_x:
            try:
                stdscr.addstr(y, x, text[:max_x - x - 1])
            except Exception:
                pass

    def show_help(self, stdscr):
        stdscr.clear()

        lines = [
            "Game ROGUELIKE",
            "",
            "УПРАВЛЕНИЕ:",
            "WASD - передвижение",
            "TAB  - переключение 2D/3D режима",
            "J    - съесть еду",
            "K    - выпить эликсир",
            "E    - прочитать свиток",
            "H    - выбрать оружие",
            "R    - таблица рекордов",
            "Q    - выход из игры",
            "",
            "ПРЕДМЕТЫ:",
            "f  Еда - восстанавливает здоровье",
            "!  Эликсир - временное усиление",
            "?  Свиток - постоянное усиление",
            ")  Оружие - увеличивает урон",
            "$  Сокровище - очки",
            "r/b/g ключи - открывают цветные двери",
            "",
            "МОНСТРЫ:",
            "z Зомби",
            "  Много здоровья, медленный.",
            "",
            "v Вампир",
            "  Быстрый, уменьшает максимум HP.",
            "  Первый удар по нему всегда промах.",
            "",
            "g Привидение",
            "  Телепортируется и становится невидимым.",
            "",
            "O Огр",
            "  Очень сильный и живучий.",
            "  Ходит на 2 клетки.",
            "",
            "s Змей-маг",
            "  Двигается по диагонали.",
            "  Может усыпить игрока.",
            "",
            "m Мимик",
            "  Притворяется предметом.",
            "",
            "ДВЕРИ:",
            "R - красная дверь",
            "B - синяя дверь",
            "G - зелёная дверь",
            "",
            "Нажмите любую клавишу для возврата..."
        ]

        for i, line in enumerate(lines):
            if i >= curses.LINES - 1:
                break

            stdscr.addstr(i, 0, line)

        stdscr.refresh()
        stdscr.getch()