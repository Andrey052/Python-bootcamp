from di.container import Container
from web.module.auth_controller import create_auth_controller
from web.module.game_controller import create_game_controller
from web.module.user_controller import create_user_controller


def register_routes(app):
    container = Container()

    app.register_blueprint(create_auth_controller(container.get_auth_service()), url_prefix="/auth")
    app.register_blueprint(
        create_game_controller(
            container.get_game_service(),
            container.get_game_repository(),
            container.get_authenticator(),
        ),
        url_prefix="/game",
    )
    app.register_blueprint(
        create_user_controller(container.get_user_service(), container.get_authenticator()),
        url_prefix="/user",
    )
