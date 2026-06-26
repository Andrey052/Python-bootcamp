import threading
from typing import Dict

from datasource.model.ds_game_model import DSGame


class GameStorage:
    def __init__(self):
        self._games: Dict[str, DSGame] = {}
        self._lock = threading.Lock()

    def save_game(self, game: DSGame) -> None:
        with self._lock:
            self._games[game.id] = game

    def get_game(self, game_id: str) -> DSGame | None:
        with self._lock:
            return self._games.get(game_id)