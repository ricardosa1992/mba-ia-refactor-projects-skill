"""Criação e atualização de tasks: confere usuário e categoria e notifica a atribuição."""
import logging

from src.errors import NotFoundError
from src.models import Category, Task, User
from src.utils.clock import utc_now

logger = logging.getLogger(__name__)


class TaskService:
    def __init__(self, notifications):
        self.notifications = notifications

    def create(self, fields):
        assignee = self._check_references(fields)
        task = Task()
        self._apply(task, fields)
        task.save()
        logger.info("Task criada: %s", task.id)
        if assignee:
            self.notifications.notify_task_assigned(assignee, task)
        return task

    def update(self, task_id, changes):
        task = self.get(task_id)
        assignee = self._check_references(changes)
        previous_user_id = task.user_id
        self._apply(task, changes)
        task.updated_at = utc_now()
        task.save()
        logger.info("Task atualizada: %s", task.id)
        if assignee and assignee.id != previous_user_id:
            self.notifications.notify_task_assigned(assignee, task)
        return task

    def delete(self, task_id):
        self.get(task_id).delete()
        logger.info("Task deletada: %s", task_id)

    @staticmethod
    def get(task_id):
        task = Task.find_by_id(task_id)
        if task is None:
            raise NotFoundError("Task não encontrada")
        return task

    @staticmethod
    def _check_references(fields):
        assignee = None
        if fields.get("user_id"):
            assignee = User.find_by_id(fields["user_id"])
            if assignee is None:
                raise NotFoundError("Usuário não encontrado")
        if fields.get("category_id") and Category.find_by_id(fields["category_id"]) is None:
            raise NotFoundError("Categoria não encontrada")
        return assignee

    @staticmethod
    def _apply(task, fields):
        for name in ("title", "description", "status", "priority", "user_id", "category_id", "due_date"):
            if name in fields:
                setattr(task, name, fields[name])  # só campos já validados pelo controller
        if "tags" in fields:
            task.set_tags(fields["tags"])
