import os

from flask import Flask, render_template

from datasource.database import db
from web.route.game_routes import register_routes

# imports are needed so SQLAlchemy sees all tables before create_all()
from datasource.model.ds_game_model import DSGame  # noqa: F401
from datasource.model.ds_user_model import DSUser  # noqa: F401


def create_app() -> Flask:
    app = Flask(__name__)
    app.config["SQLALCHEMY_DATABASE_URI"] = (
        # Добавить свою базу данных SQL.
    )
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    db.init_app(app)
    with app.app_context():
        db.create_all()

    register_routes(app)

    @app.route("/", methods=["GET"])
    def index():
        return "Tic-Tac-Toe API is working!"

    @app.route("/ui", methods=["GET"])
    def ui():
        return render_template("index.html")

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(host="0.0.0.0", port=5000, debug=True, threaded=True)
