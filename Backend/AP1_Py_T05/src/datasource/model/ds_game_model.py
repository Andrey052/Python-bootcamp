from datasource.database import db


class DSGame(db.Model):
    __tablename__ = "games"

    id = db.Column(db.String(36), primary_key=True)
    board = db.Column(db.JSON, nullable=False)

    player_x_id = db.Column(db.String(36), db.ForeignKey("users.id"), nullable=True)
    player_o_id = db.Column(db.String(36), db.ForeignKey("users.id"), nullable=True)
    current_turn_id = db.Column(db.String(36), db.ForeignKey("users.id"), nullable=True)
    winner_id = db.Column(db.String(36), db.ForeignKey("users.id"), nullable=True)

    state = db.Column(db.String(32), nullable=False, index=True)
    vs_computer = db.Column(db.Boolean, nullable=False, default=True)
    computer_difficulty = db.Column(db.String(16), nullable=False, default="hard")

    x_mark = db.Column(db.Integer, nullable=False, default=1)
    o_mark = db.Column(db.Integer, nullable=False, default=2)

    created_at = db.Column(db.DateTime, nullable=False, server_default=db.func.now())
