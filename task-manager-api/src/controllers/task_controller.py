from flask import jsonify, request

from src.errors import ValidationError
from src.models import Task
from src.models.task import (
    DATE_FORMAT,
    DEFAULT_PRIORITY,
    PRIORITY_MAX,
    PRIORITY_MIN,
    STATUS_PENDING,
    STATUSES,
    TITLE_MAX_LENGTH,
    TITLE_MIN_LENGTH,
)
from src.validators import (
    optional_text,
    parse_date,
    parse_int,
    parse_optional_query_int,
    parse_pagination,
    require_object,
)

PRIORITY_RANGE_MESSAGE = "Prioridade deve ser entre 1 e 5"
DESCRIPTION_INVALID = "Descrição inválida"
TAGS_INVALID = "Tags inválidas"


def _validate_title(title):
    if not isinstance(title, str):
        raise ValidationError("Título inválido")
    if len(title) < TITLE_MIN_LENGTH:
        raise ValidationError("Título muito curto")
    if len(title) > TITLE_MAX_LENGTH:
        raise ValidationError("Título muito longo")
    return title


def _validate_status(status):
    if status not in STATUSES:
        raise ValidationError("Status inválido")
    return status


def _validate_priority(priority):
    value = parse_int(priority, "Prioridade inválida")
    if value < PRIORITY_MIN or value > PRIORITY_MAX:
        raise ValidationError(PRIORITY_RANGE_MESSAGE)
    return value


def _optional_id(value, field):
    if not value:  # ausente ou vazio: task sem dono/categoria, como no original
        return None
    return parse_int(value, f"{field} deve ser um número inteiro")


def _validate_tags(tags):
    """Texto separado por vírgula ou lista de textos; o model junta a lista com ","."""
    if tags is None or isinstance(tags, str):
        return tags
    if isinstance(tags, list) and all(isinstance(tag, str) for tag in tags):
        return tags
    raise ValidationError(TAGS_INVALID)


class TaskController:
    def __init__(self, task_service, report_service, default_per_page, max_per_page):
        self.tasks = task_service
        self.reports = report_service
        self.default_per_page = default_per_page
        self.max_per_page = max_per_page

    def list_tasks(self):
        page, per_page = parse_pagination(request.args, self.default_per_page, self.max_per_page)
        tasks = Task.list_with_relations(page, per_page)
        return jsonify([task.to_dict_with_relations() for task in tasks]), 200

    def get_task(self, task_id):
        return jsonify(self.tasks.get(task_id).to_dict_with_overdue()), 200

    def create_task(self):
        data = require_object(request.get_json(silent=True))
        if not data.get("title"):
            raise ValidationError("Título é obrigatório")
        fields = {
            "title": _validate_title(data["title"]),
            "description": optional_text(data.get("description", ""), DESCRIPTION_INVALID),
            "status": _validate_status(data.get("status", STATUS_PENDING)),
            "priority": _validate_priority(data.get("priority", DEFAULT_PRIORITY)),
            "user_id": _optional_id(data.get("user_id"), "user_id"),
            "category_id": _optional_id(data.get("category_id"), "category_id"),
        }
        if data.get("due_date"):
            fields["due_date"] = parse_date(data["due_date"], DATE_FORMAT, "Formato de data inválido. Use YYYY-MM-DD")
        if data.get("tags"):
            fields["tags"] = _validate_tags(data["tags"])
        task = self.tasks.create(fields)
        return jsonify(task.to_dict()), 201

    def update_task(self, task_id):
        self.tasks.get(task_id)  # 404 antes de validar o body, como no original
        data = require_object(request.get_json(silent=True))
        changes = {}
        if "title" in data:
            changes["title"] = _validate_title(data["title"])
        if "description" in data:
            changes["description"] = optional_text(data["description"], DESCRIPTION_INVALID)
        if "status" in data:
            changes["status"] = _validate_status(data["status"])
        if "priority" in data:
            changes["priority"] = _validate_priority(data["priority"])
        if "user_id" in data:
            changes["user_id"] = _optional_id(data["user_id"], "user_id")
        if "category_id" in data:
            changes["category_id"] = _optional_id(data["category_id"], "category_id")
        if "due_date" in data:
            changes["due_date"] = (
                parse_date(data["due_date"], DATE_FORMAT, "Formato de data inválido") if data["due_date"] else None
            )
        if "tags" in data:
            changes["tags"] = _validate_tags(data["tags"])
        task = self.tasks.update(task_id, changes)
        return jsonify(task.to_dict()), 200

    def delete_task(self, task_id):
        self.tasks.delete(task_id)
        return jsonify({"message": "Task deletada com sucesso"}), 200

    def search_tasks(self):
        page, per_page = parse_pagination(request.args, self.default_per_page, self.max_per_page)
        tasks = Task.search(
            text=request.args.get("q", ""),
            status=request.args.get("status", ""),
            priority=parse_optional_query_int(request.args, "priority"),
            user_id=parse_optional_query_int(request.args, "user_id"),
            page=page,
            per_page=per_page,
        )
        return jsonify([task.to_dict() for task in tasks]), 200

    def task_stats(self):
        return jsonify(self.reports.task_stats()), 200
