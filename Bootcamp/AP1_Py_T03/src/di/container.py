from datasource.repository.game_repository import GameRepository
from datasource.storage.game_storage import GameStorage
from domain.service.game_service_impl import GameService

class Container:
    _storage_instance = None

    def __init__(self):
        if Container._storage_instance is None:
            Container._storage_instance = GameStorage()

        self.storage = Container._storage_instance
        self.repository = GameRepository(self.storage)
        self.service = GameService(self.repository)

    def get_storage(self):
        return self.storage

    def get_repository(self):
        return self.repository

    def get_service(self):
        return self.service