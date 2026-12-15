import logging

from flask import jsonify, request

from src.errors import ConflictError, ForbiddenError, NotFoundError, UnauthorizedError, ValidationError
from src.models import Task, User
from src.models.user import MIN_PASSWORD_LENGTH, ROLE_USER, ROLES, is_valid_email
from src.validators import parse_pagination, require_object, require_text

logger = logging.getLogger(__name__)


def _find_user(user_id):
    user = User.find_by_id(user_id)
    if user is None:
        raise NotFoundError("Usuário não encontrado")
    return user


def _check_email_available(email, user_id=None):
    existing = User.find_by_email(email)
    if existing and existing.id != user_id:
        raise ConflictError("Email já cadastrado")


def _validate_role(role):
    if role not in ROLES:
        raise ValidationError("Role inválido")
    return role


class UserController:
    def __init__(self, token_service, default_per_page, max_per_page):
        self.tokens = token_service
        self.default_per_page = default_per_page
        self.max_per_page = max_per_page

    def list_users(self):
        page, per_page = parse_pagination(request.args, self.default_per_page, self.max_per_page)
        task_totals = Task.totals_by_user()
        users = User.list_all(page, per_page)
        return jsonify([
            {**user.to_dict(), "task_count": task_totals.get(user.id, (0, 0))[0]} for user in users
        ]), 200

    def get_user(self, user_id):
        user = _find_user(user_id)
        data = user.to_dict()
        data["tasks"] = [task.to_dict() for task in Task.list_by_user(user_id)]
        return jsonify(data), 200

    def create_user(self):
        data = require_object(request.get_json(silent=True))
        name, email, password = data.get("name"), data.get("email"), data.get("password")
        if not name:
            raise ValidationError("Nome é obrigatório")
        if not email:
            raise ValidationError("Email é obrigatório")
        if not password:
            raise ValidationError("Senha é obrigatória")
        if not is_valid_email(email):
            raise ValidationError("Email inválido")
        if not isinstance(password, str) or len(password) < MIN_PASSWORD_LENGTH:
            raise ValidationError(f"Senha deve ter no mínimo {MIN_PASSWORD_LENGTH} caracteres")
        _check_email_available(email)

        user = User(name=require_text(name, "Nome inválido"), email=email, role=_validate_role(data.get("role", ROLE_USER)))
        user.set_password(password)
        user.save()
        logger.info("Usuário criado: %s", user.id)
        return jsonify(user.to_dict()), 201

    def update_user(self, user_id):
        user = _find_user(user_id)
        data = require_object(request.get_json(silent=True))
        if "name" in data:
            if not isinstance(data["name"], str):  # null violava o NOT NULL e virava 500
                raise ValidationError("Nome é obrigatório")
            user.name = data["name"]
        if "email" in data:
            if not is_valid_email(data["email"]):
                raise ValidationError("Email inválido")
            _check_email_available(data["email"], user_id)
            user.email = data["email"]
        if "password" in data:
            if not isinstance(data["password"], str) or len(data["password"]) < MIN_PASSWORD_LENGTH:
                raise ValidationError("Senha muito curta")
            user.set_password(data["password"])
        if "role" in data:
            user.role = _validate_role(data["role"])
        if "active" in data:
            if not isinstance(data["active"], bool):
                raise ValidationError("Campo active deve ser booleano")
            user.active = data["active"]
        user.save()
        return jsonify(user.to_dict()), 200

    def delete_user(self, user_id):
        _find_user(user_id).delete()  # as tasks do usuário saem na mesma transação (cascade do model)
        logger.info("Usuário deletado: %s", user_id)
        return jsonify({"message": "Usuário deletado com sucesso"}), 200

    def get_user_tasks(self, user_id):
        _find_user(user_id)
        page, per_page = parse_pagination(request.args, self.default_per_page, self.max_per_page)
        tasks = Task.list_by_user(user_id, page, per_page)
        return jsonify([task.to_summary_dict() for task in tasks]), 200

    def login(self):
        data = require_object(request.get_json(silent=True))
        email, password = data.get("email"), data.get("password")
        if not email or not password:
            raise ValidationError("Email e senha são obrigatórios")

        user = User.find_by_email(email)
        if user is None or not isinstance(password, str) or not user.check_password(password):
            raise UnauthorizedError("Credenciais inválidas")
        if not user.active:
            raise ForbiddenError("Usuário inativo")

        return jsonify({
            "message": "Login realizado com sucesso",
            "user": user.to_dict(),
            "token": self.tokens.issue(user),
        }), 200
