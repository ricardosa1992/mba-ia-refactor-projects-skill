from sqlalchemy.orm import joinedload

from src.database import db
from src.models.base import PersistenceMixin
from src.utils.clock import utc_now

STATUS_PENDING = "pending"
STATUS_IN_PROGRESS = "in_progress"
STATUS_DONE = "done"
STATUS_CANCELLED = "cancelled"
STATUSES = (STATUS_PENDING, STATUS_IN_PROGRESS, STATUS_DONE, STATUS_CANCELLED)
CLOSED_STATUSES = (STATUS_DONE, STATUS_CANCELLED)  # tasks fechadas nunca ficam atrasadas

PRIORITY_MIN = 1
PRIORITY_MAX = 5
DEFAULT_PRIORITY = 3
HIGH_PRIORITY_MAX = 2  # prioridades 1 e 2 contam como alta prioridade
PRIORITY_LABELS = {1: "critical", 2: "high", 3: "medium", 4: "low", 5: "minimal"}

TITLE_MIN_LENGTH = 3
TITLE_MAX_LENGTH = 200
DATE_FORMAT = "%Y-%m-%d"


def completion_rate(done, total):
    return round((done / total) * 100, 2) if total > 0 else 0


class Task(PersistenceMixin, db.Model):
    __tablename__ = "tasks"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=True)
    status = db.Column(db.String(50), default=STATUS_PENDING)
    priority = db.Column(db.Integer, default=DEFAULT_PRIORITY)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True)
    category_id = db.Column(db.Integer, db.ForeignKey("categories.id"), nullable=True)
    created_at = db.Column(db.DateTime, default=utc_now)
    updated_at = db.Column(db.DateTime, default=utc_now, onupdate=utc_now)
    due_date = db.Column(db.DateTime, nullable=True)
    tags = db.Column(db.String(500), nullable=True)

    user = db.relationship("User", back_populates="tasks")
    category = db.relationship("Category", backref="tasks")

    # ---------- regras da entidade ----------

    def is_overdue(self, now=None):
        if not self.due_date or self.status in CLOSED_STATUSES:
            return False
        return self.due_date < (now or utc_now())

    def set_tags(self, tags):
        self.tags = ",".join(tags) if isinstance(tags, list) else tags

    @staticmethod
    def overdue_condition(now):
        """O mesmo critério de is_overdue, em SQL."""
        return db.and_(
            Task.due_date.isnot(None),
            Task.due_date < now,
            Task.status.notin_(CLOSED_STATUSES),
        )

    # ---------- serialização ----------

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "status": self.status,
            "priority": self.priority,
            "user_id": self.user_id,
            "category_id": self.category_id,
            "created_at": str(self.created_at),
            "updated_at": str(self.updated_at),
            "due_date": str(self.due_date) if self.due_date else None,
            "tags": self.tags.split(",") if self.tags else [],
        }

    def to_dict_with_overdue(self):
        data = self.to_dict()
        data["overdue"] = self.is_overdue()
        return data

    def to_dict_with_relations(self):
        data = self.to_dict_with_overdue()
        data["user_name"] = self.user.name if self.user else None
        data["category_name"] = self.category.name if self.category else None
        return data

    def to_summary_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "status": self.status,
            "priority": self.priority,
            "created_at": str(self.created_at),
            "due_date": str(self.due_date) if self.due_date else None,
            "overdue": self.is_overdue(),
        }

    # ---------- consultas ----------

    @staticmethod
    def _paginate(stmt, page, per_page):
        """Sem page, a lista completa, como antes da paginação."""
        if page is None:
            return stmt
        return stmt.limit(per_page).offset((page - 1) * per_page)

    @classmethod
    def list_with_relations(cls, page=None, per_page=None):
        stmt = db.select(cls).options(joinedload(cls.user), joinedload(cls.category)).order_by(cls.id)
        return db.session.execute(cls._paginate(stmt, page, per_page)).scalars().all()

    @classmethod
    def list_by_user(cls, user_id, page=None, per_page=None):
        stmt = db.select(cls).filter_by(user_id=user_id).order_by(cls.id)
        return db.session.execute(cls._paginate(stmt, page, per_page)).scalars().all()

    @classmethod
    def search(cls, text=None, status=None, priority=None, user_id=None, page=None, per_page=None):
        stmt = db.select(cls)
        if text:
            pattern = f"%{text}%"  # o ORM passa o valor como parâmetro
            stmt = stmt.where(db.or_(cls.title.like(pattern), cls.description.like(pattern)))
        if status:
            stmt = stmt.where(cls.status == status)
        if priority is not None:
            stmt = stmt.where(cls.priority == priority)
        if user_id is not None:
            stmt = stmt.where(cls.user_id == user_id)
        return db.session.execute(cls._paginate(stmt.order_by(cls.id), page, per_page)).scalars().all()

    @classmethod
    def count_by_status(cls, user_id=None):
        stmt = db.select(cls.status, db.func.count(cls.id)).group_by(cls.status)
        if user_id is not None:
            stmt = stmt.where(cls.user_id == user_id)
        counts = {status: 0 for status in STATUSES}  # o GROUP BY omite status sem registros
        counts.update({status: total for status, total in db.session.execute(stmt).all() if status in counts})
        return counts

    @classmethod
    def count_by_priority(cls):
        stmt = db.select(cls.priority, db.func.count(cls.id)).group_by(cls.priority)
        counts = {priority: 0 for priority in PRIORITY_LABELS}
        counts.update({p: total for p, total in db.session.execute(stmt).all() if p in counts})
        return counts

    @classmethod
    def count_where(cls, *conditions):
        return db.session.scalar(db.select(db.func.count(cls.id)).where(*conditions))

    @classmethod
    def list_overdue(cls, now):
        stmt = db.select(cls).where(cls.overdue_condition(now)).order_by(cls.id)
        return db.session.execute(stmt).scalars().all()

    @classmethod
    def totals_by_user(cls):
        """{user_id: (total, concluídas)} numa única query."""
        done = db.func.sum(db.case((cls.status == STATUS_DONE, 1), else_=0))
        stmt = db.select(cls.user_id, db.func.count(cls.id), done).where(cls.user_id.isnot(None)).group_by(cls.user_id)
        return {user_id: (total, int(done_count or 0)) for user_id, total, done_count in db.session.execute(stmt).all()}

    @classmethod
    def count_by_category(cls):
        stmt = (
            db.select(cls.category_id, db.func.count(cls.id))
            .where(cls.category_id.isnot(None))
            .group_by(cls.category_id)
        )
        return dict(db.session.execute(stmt).all())
