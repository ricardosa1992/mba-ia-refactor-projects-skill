"""Registro do ORM e criação do schema."""
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


def init_app(app, database_url):
    app.config["SQLALCHEMY_DATABASE_URI"] = database_url
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    db.init_app(app)
    with app.app_context():
        from src import models  # noqa: F401  registra as tabelas antes do create_all
        db.create_all()
