from di.container import Container
from web.module.game_controller import create_game_controller


def register_routes(app):
    container = Container()
    service = container.get_service()
    repository = container.get_repository()

    bp = create_game_controller(service, repository)
    app.register_blueprint(bp, url_prefix="/game")