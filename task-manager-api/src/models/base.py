"""Operações de persistência comuns aos models."""
from src.database import db


class PersistenceMixin:
    @classmethod
    def find_by_id(cls, record_id):
        return db.session.get(cls, record_id)

    @classmethod
    def count(cls):
        return db.session.scalar(db.select(db.func.count(cls.id)))

    def save(self):
        try:
            db.session.add(self)
            db.session.commit()
        except Exception:
            db.session.rollback()
            raise
        return self

    def delete(self):
        try:
            db.session.delete(self)
            db.session.commit()
        except Exception:
            db.session.rollback()
            raise
