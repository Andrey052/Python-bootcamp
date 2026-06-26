import json
from pathlib import Path

from domain.enums import TileType, ItemType, EnemyType
from domain.models import (
    Position,
    Item,
    Backpack,
    Character,
    Enemy,
    Room,
    Corridor,
    Level,
    GameStats,
    GameSession,
    ActiveEffect,
)


class SaveRepository:
    def __init__(self, save_path="data/save.json", records_path="data/records.json"):
        self.save_path = Path(save_path)
        self.records_path = Path(records_path)
        self.save_path.parent.mkdir(exist_ok=True)

    def save_session(self, session: GameSession):
        data = self.session_to_dict(session)

        self.save_path.write_text(
            json.dumps(data, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    def load_session(self):
        if not self.save_path.exists():
            return None

        data = json.loads(self.save_path.read_text(encoding="utf-8"))
        return self.session_from_dict(data)

    def add_record(self, session: GameSession):
        records = self.load_records()

        record = {
            "treasures": session.stats.treasures,
            "level": session.stats.reached_level,
            "kills": session.stats.killed_enemies,
            "steps": session.stats.steps,
            "hits_dealt": session.stats.hits_dealt,
            "hits_taken": session.stats.hits_taken,
            "eaten_food": session.stats.eaten_food,
            "used_elixirs": session.stats.used_elixirs,
            "used_scrolls": session.stats.used_scrolls,
        }

        records.append(record)
        records.sort(key=lambda x: x["treasures"], reverse=True)

        self.records_path.write_text(
            json.dumps(records, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    def load_records(self):
        if not self.records_path.exists():
            return []

        return json.loads(self.records_path.read_text(encoding="utf-8"))


    def session_to_dict(self, session: GameSession) -> dict:
        return {
            "level_index": session.level_index,
            "is_finished": session.is_finished,
            "is_victory": session.is_victory,
            "view_mode": session.view_mode,
            "player_angle": session.player_angle,
            "player": self.character_to_dict(session.player),
            "level": self.level_to_dict(session.current_level),
            "stats": self.stats_to_dict(session.stats),
        }

    def position_to_dict(self, pos: Position | None):
        if pos is None:
            return None

        return {
            "x": pos.x,
            "y": pos.y,
        }

    def item_to_dict(self, item: Item | None):
        if item is None:
            return None

        return {
            "type": item.type.value,
            "subtype": item.subtype,
            "health": item.health,
            "max_health": item.max_health,
            "agility": item.agility,
            "strength": item.strength,
            "cost": item.cost,
            "duration": item.duration,
            "key_color": item.key_color,
        }

    def active_effect_to_dict(self, effect: ActiveEffect):
        return {
            "strength": effect.strength,
            "agility": effect.agility,
            "max_health": effect.max_health,
            "turns_left": effect.turns_left,
        }

    def backpack_to_dict(self, backpack: Backpack):
        items = {}

        for item_type, item_list in backpack.items.items():
            items[item_type.value] = [
                self.item_to_dict(item)
                for item in item_list
            ]

        return {
            "treasures": backpack.treasures,
            "items": items,
        }

    def character_to_dict(self, character: Character):
        return {
            "position": self.position_to_dict(character.position),
            "max_health": character.max_health,
            "health": character.health,
            "agility": character.agility,
            "strength": character.strength,
            "weapon": self.item_to_dict(character.weapon),
            "backpack": self.backpack_to_dict(character.backpack),
            "sleeping_turns": character.sleeping_turns,
            "active_effects": [
                self.active_effect_to_dict(effect)
                for effect in character.active_effects
            ],
        }

    def enemy_to_dict(self, enemy: Enemy):
        return {
            "type": enemy.type.value,
            "position": self.position_to_dict(enemy.position),
            "max_health": enemy.max_health,
            "health": enemy.health,
            "agility": enemy.agility,
            "strength": enemy.strength,
            "hostility": enemy.hostility,
            "first_hit_missed": enemy.first_hit_missed,
            "invisible": enemy.invisible,
            "rest_turn": enemy.rest_turn,
        }

    def room_to_dict(self, room: Room):
        return {
            "id": room.id,
            "x": room.x,
            "y": room.y,
            "width": room.width,
            "height": room.height,
            "is_start": room.is_start,
            "is_exit": room.is_exit,
        }

    def corridor_to_dict(self, corridor: Corridor):
        return {
            "start_room_id": corridor.start_room_id,
            "end_room_id": corridor.end_room_id,
            "points": [
                self.position_to_dict(pos)
                for pos in corridor.points
            ],
        }

    def level_to_dict(self, level: Level):
        return {
            "index": level.index,
            "width": level.width,
            "height": level.height,
            "tiles": [
                [tile.value for tile in row]
                for row in level.tiles
            ],
            "rooms": [
                self.room_to_dict(room)
                for room in level.rooms
            ],
            "corridors": [
                self.corridor_to_dict(corridor)
                for corridor in level.corridors
            ],
            "enemies": [
                self.enemy_to_dict(enemy)
                for enemy in level.enemies
            ],
            "items": [
                {
                    "position": self.position_to_dict(pos),
                    "item": self.item_to_dict(item),
                }
                for pos, item in level.items.items()
            ],
            "exit_position": self.position_to_dict(level.exit_position),
            "visible": [
                self.position_to_dict(pos)
                for pos in level.visible
            ],
            "explored": [
                self.position_to_dict(pos)
                for pos in level.explored
            ],
            "explored_rooms": list(level.explored_rooms),
        }

    def stats_to_dict(self, stats: GameStats):
        return {
            "treasures": stats.treasures,
            "reached_level": stats.reached_level,
            "killed_enemies": stats.killed_enemies,
            "eaten_food": stats.eaten_food,
            "used_elixirs": stats.used_elixirs,
            "used_scrolls": stats.used_scrolls,
            "hits_dealt": stats.hits_dealt,
            "hits_taken": stats.hits_taken,
            "steps": stats.steps,
        }


    def session_from_dict(self, data: dict) -> GameSession:
        session = GameSession(
            player=self.character_from_dict(data["player"]),
            current_level=self.level_from_dict(data["level"]),
            level_index=data["level_index"],
            stats=self.stats_from_dict(data["stats"]),
            is_finished=data.get("is_finished", False),
            is_victory=data.get("is_victory", False),
            view_mode=data.get("view_mode", "2d"),
            player_angle=data.get("player_angle", 0.0),
        )

        return session

    def position_from_dict(self, data):
        if data is None:
            return None

        return Position(
            x=data["x"],
            y=data["y"],
        )

    def item_from_dict(self, data):
        if data is None:
            return None

        return Item(
            type=ItemType(data["type"]),
            subtype=data.get("subtype", ""),
            health=data.get("health", 0),
            max_health=data.get("max_health", 0),
            agility=data.get("agility", 0),
            strength=data.get("strength", 0),
            cost=data.get("cost", 0),
            duration=data.get("duration", 0),
            key_color=data.get("key_color", ""),
        )

    def active_effect_from_dict(self, data):
        return ActiveEffect(
            strength=data.get("strength", 0),
            agility=data.get("agility", 0),
            max_health=data.get("max_health", 0),
            turns_left=data.get("turns_left", 0),
        )

    def backpack_from_dict(self, data):
        backpack = Backpack()
        backpack.treasures = data.get("treasures", 0)

        raw_items = data.get("items", {})

        for item_type_value, item_list in raw_items.items():
            item_type = ItemType(item_type_value)

            backpack.items[item_type] = [
                self.item_from_dict(item_data)
                for item_data in item_list
            ]

        return backpack

    def character_from_dict(self, data):
        character = Character(
            position=self.position_from_dict(data["position"]),
            max_health=data["max_health"],
            health=data["health"],
            agility=data["agility"],
            strength=data["strength"],
            weapon=self.item_from_dict(data.get("weapon")),
            backpack=self.backpack_from_dict(data.get("backpack", {})),
            sleeping_turns=data.get("sleeping_turns", 0),
        )

        character.active_effects = [
            self.active_effect_from_dict(effect_data)
            for effect_data in data.get("active_effects", [])
        ]

        return character

    def enemy_from_dict(self, data):
        return Enemy(
            type=EnemyType(data["type"]),
            position=self.position_from_dict(data["position"]),
            max_health=data["max_health"],
            health=data["health"],
            agility=data["agility"],
            strength=data["strength"],
            hostility=data["hostility"],
            first_hit_missed=data.get("first_hit_missed", False),
            invisible=data.get("invisible", False),
            rest_turn=data.get("rest_turn", False),
        )

    def room_from_dict(self, data):
        return Room(
            id=data["id"],
            x=data["x"],
            y=data["y"],
            width=data["width"],
            height=data["height"],
            is_start=data.get("is_start", False),
            is_exit=data.get("is_exit", False),
        )

    def corridor_from_dict(self, data):
        return Corridor(
            start_room_id=data["start_room_id"],
            end_room_id=data["end_room_id"],
            points=[
                self.position_from_dict(pos_data)
                for pos_data in data.get("points", [])
            ],
        )

    def level_from_dict(self, data):
        tiles = [
            [
                TileType(cell)
                for cell in row
            ]
            for row in data["tiles"]
        ]

        level = Level(
            index=data["index"],
            width=data["width"],
            height=data["height"],
            tiles=tiles,
            rooms=[
                self.room_from_dict(room_data)
                for room_data in data["rooms"]
            ],
            corridors=[
                self.corridor_from_dict(corridor_data)
                for corridor_data in data.get("corridors", [])
            ],
            enemies=[
                self.enemy_from_dict(enemy_data)
                for enemy_data in data.get("enemies", [])
            ],
            items={
                self.position_from_dict(item_data["position"]): self.item_from_dict(
                    item_data["item"]
                )
                for item_data in data.get("items", [])
            },
            exit_position=self.position_from_dict(
                data.get("exit_position")
            ),
        )

        level.visible = {
            self.position_from_dict(pos_data)
            for pos_data in data.get("visible", [])
        }

        level.explored = {
            self.position_from_dict(pos_data)
            for pos_data in data.get("explored", [])
        }

        level.explored_rooms = set(data.get("explored_rooms", []))

        return level

    def stats_from_dict(self, data):
        return GameStats(
            treasures=data.get("treasures", 0),
            reached_level=data.get("reached_level", 1),
            killed_enemies=data.get("killed_enemies", 0),
            eaten_food=data.get("eaten_food", 0),
            used_elixirs=data.get("used_elixirs", 0),
            used_scrolls=data.get("used_scrolls", 0),
            hits_dealt=data.get("hits_dealt", 0),
            hits_taken=data.get("hits_taken", 0),
            steps=data.get("steps", 0),
        )