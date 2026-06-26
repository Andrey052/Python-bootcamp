from uuid import UUID

from datasource.database import db
from datasource.mapper.game_mapper import domain_to_ds, ds_to_domain, update_ds_from_domain
from datasource.model.ds_game_model import DSGame
from datasource.model.ds_user_model import DSUser
from datasource.repository.game_repository_interface import GameRepositoryInterface
from domain.model.game_model import Game, GameState
from domain.model.leaderboard_model import LeaderboardItem
from sqlalchemy import Float, case, cast, func, literal_column, union_all


class GameRepository(GameRepositoryInterface):
    def save(self, game: Game) -> None:
        ds_game = db.session.get(DSGame, str(game.id))

        if ds_game is None:
            db.session.add(domain_to_ds(game))
        else:
            update_ds_from_domain(ds_game, game)

        db.session.commit()

    def get(self, game_id: UUID) -> Game | None:
        ds_game = db.session.get(DSGame, str(game_id))
        return ds_to_domain(ds_game) if ds_game else None

    def list_available(self) -> list[Game]:
        rows = DSGame.query.filter_by(
            state=GameState.WAITING_FOR_PLAYERS.value,
            vs_computer=False,
        ).all()

        return [ds_to_domain(row) for row in rows]

    def list_by_user(self, user_id: UUID) -> list[Game]:
        uid = str(user_id)

        rows = DSGame.query.filter(
            (DSGame.player_x_id == uid) | (DSGame.player_o_id == uid)
        ).all()

        return [ds_to_domain(row) for row in rows]

    def list_finished_by_user(self, user_id: UUID) -> list[Game]:
        uid = str(user_id)

        rows = DSGame.query.filter(
            ((DSGame.player_x_id == uid) | (DSGame.player_o_id == uid)),
            DSGame.state.in_([
                GameState.WIN.value,
                GameState.DRAW.value,
            ]),
        ).order_by(DSGame.created_at.desc()).all()

        return [ds_to_domain(row) for row in rows]

    def get_leaderboard(self, limit: int) -> list[dict]:
        finished_games_filter = DSGame.state.in_([
            GameState.WIN.value,
            GameState.DRAW.value,
        ])

        # Один SQL-запрос формирует статистику по каждому участнику завершённых игр:
        # total = все завершённые игры пользователя, wins = игры, где он winner_id.
        x_players = db.session.query(
            DSGame.player_x_id.label("user_id"),
            DSGame.winner_id.label("winner_id"),
        ).filter(
            finished_games_filter,
            DSGame.player_x_id.isnot(None),
        ).statement

        o_players = db.session.query(
            DSGame.player_o_id.label("user_id"),
            DSGame.winner_id.label("winner_id"),
        ).filter(
            finished_games_filter,
            DSGame.player_o_id.isnot(None),
        ).statement

        participants = union_all(x_players, o_players).subquery()

        rows = db.session.query(
            DSUser.id.label("user_id"),
            DSUser.login.label("login"),
            (
                cast(
                    func.sum(
                        case(
                            (participants.c.winner_id == participants.c.user_id, 1),
                            else_=0,
                        )
                    ),
                    Float,
                ) / func.count(literal_column("1"))
            ).label("win_ratio"),
        ).join(
            DSUser,
            DSUser.id == participants.c.user_id,
        ).group_by(
            DSUser.id,
            DSUser.login,
        ).order_by(
            literal_column("win_ratio").desc(),
        ).limit(limit).all()

        leaderboard_items = [
            LeaderboardItem(
                user_id=UUID(row.user_id),
                login=row.login,
                win_ratio=float(row.win_ratio or 0),
            )
            for row in rows
        ]

        return [
            {
                "userId": str(item.user_id),
                "login": item.login,
                "winRatio": item.win_ratio,
            }
            for item in leaderboard_items
        ]
