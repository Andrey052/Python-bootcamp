import os

from flask_jwt_extended import JWTManager
from flask import Flask, render_template

from datasource.database import db
from web.route.game_routes import register_routes

# imports are needed so SQLAlchemy sees all tables before create_all()
from datasource.model.ds_game_model import DSGame  # noqa: F401
from datasource.model.ds_user_model import DSUser  # noqa: F401

load_dotenv()

def create_app() -> Flask:
    app = Flask(__name__)

    app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv("DATABASE_URL")
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    app.config["JWT_SECRET_KEY"] = os.getenv("JWT_SECRET_KEY")
    app.config["JWT_ACCESS_TOKEN_EXPIRES"] = 900
    app.config["JWT_REFRESH_TOKEN_EXPIRES"] = 2592000

    JWTManager(app)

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
    app.run(host="0.0.0.0", port=5000, debug=False, threaded=True)
