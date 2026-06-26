from datasource.database import db


class DSUser(db.Model):
    __tablename__ = "users"

    id = db.Column(db.String(36), primary_key=True)
    login = db.Column(db.String(80), unique=True, nullable=False, index=True)
    password = db.Column(db.String(255), nullable=False)
