import curses
from presentation.curses_app import CursesApp


def main():
    app = CursesApp()
    curses.wrapper(app.run)


if __name__ == "__main__":
    main()