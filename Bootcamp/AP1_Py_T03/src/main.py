from flask import Flask, render_template
from web.route.game_routes import register_routes


def create_app() -> Flask:
    app = Flask(__name__)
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