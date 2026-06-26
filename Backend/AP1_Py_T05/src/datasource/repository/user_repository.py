from uuid import UUID

from datasource.database import db
from datasource.mapper.user_mapper import domain_to_ds, ds_to_domain
from datasource.model.ds_user_model import DSUser
from domain.model.user_model import User


class UserRepository:
    def save(self, user: User) -> None:
        db.session.add(domain_to_ds(user))
        db.session.commit()

    def get(self, user_id: UUID) -> User | None:
        row = db.session.get(DSUser, str(user_id))
        return ds_to_domain(row) if row else None

    def get_by_login(self, login: str) -> User | None:
        row = DSUser.query.filter_by(login=login).first()
        return ds_to_domain(row) if row else None
