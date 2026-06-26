from uuid import UUID
from datasource.model.ds_user_model import DSUser
from domain.model.user_model import User


def domain_to_ds(user: User) -> DSUser:
    return DSUser(id=str(user.id), login=user.login, password=user.password)


def ds_to_domain(ds_user: DSUser) -> User:
    return User(id=UUID(ds_user.id), login=ds_user.login, password=ds_user.password)
