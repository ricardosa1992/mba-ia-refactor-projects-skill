import hashlib
import hmac
import re

from sqlalchemy.exc import IntegrityError
from werkzeug.security import check_password_hash, generate_password_hash

from src.database import db
from src.errors import ConflictError
from src.models.base import PersistenceMixin
from src.utils.clock import utc_now

ROLE_USER = "user"
ROLE_ADMIN = "admin"
ROLE_MANAGER = "manager"
ROLES = (ROLE_USER, ROLE_ADMIN, ROLE_MANAGER)
MIN_PASSWORD_LENGTH = 8
EMAIL_PATTERN = re.compile(r"^[a-zA-Z0-9+_.-]+@[a-zA-Z0-9.-]+$")
_MODERN_HASH_PREFIXES = ("scrypt:", "pbkdf2:")


def is_valid_email(email):
    return isinstance(email, str) and EMAIL_PATTERN.match(email) is not None


class User(PersistenceMixin, db.Model):
    __tablename__ = "users"

    PUBLIC_FIELDS = ("id", "name", "email", "role", "active")

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(50), default=ROLE_USER)
    active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=utc_now)

    tasks = db.relationship("Task", back_populates="user", cascade="all, delete-orphan")

    def to_dict(self):
        """Serialização pública: o hash da senha nunca sai."""
        data = {field: getattr(self, field) for field in self.PUBLIC_FIELDS}
        data["created_at"] = str(self.created_at)
        return data

    def save(self):
        try:
            return super().save()
        except IntegrityError:  # email único violado entre a checagem e o commit
            raise ConflictError("Email já cadastrado") from None

    def set_password(self, password):
        self.password = generate_password_hash(password)

    def check_password(self, password):
        """Confere a senha; um hash MD5 legado que confere é regravado com o algoritmo novo."""
        if self.password.startswith(_MODERN_HASH_PREFIXES):
            return check_password_hash(self.password, password)
        if self._matches_legacy_hash(password):
            self.set_password(password)
            self.save()
            return True
        return False

    def _matches_legacy_hash(self, password):
        legacy = hashlib.md5(password.encode()).hexdigest()  # formato do original, só para migrar
        return hmac.compare_digest(self.password, legacy)

    @classmethod
    def find_by_email(cls, email):
        return db.session.execute(db.select(cls).filter_by(email=email)).scalar_one_or_none()

    @classmethod
    def list_all(cls, page=None, per_page=None):
        stmt = db.select(cls).order_by(cls.id)
        if page is not None:
            stmt = stmt.limit(per_page).offset((page - 1) * per_page)
        return db.session.execute(stmt).scalars().all()
