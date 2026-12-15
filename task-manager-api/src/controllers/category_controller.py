from flask import jsonify, request

from src.errors import NotFoundError, ValidationError
from src.models import Category
from src.models.category import DEFAULT_COLOR
from src.validators import optional_text, require_object, require_text

NAME_INVALID = "Nome inválido"
DESCRIPTION_INVALID = "Descrição inválida"
COLOR_INVALID = "Cor inválida"


def _find_category(category_id):
    category = Category.find_by_id(category_id)
    if category is None:
        raise NotFoundError("Categoria não encontrada")
    return category


class CategoryController:
    def __init__(self, report_service):
        self.reports = report_service

    def list_categories(self):
        return jsonify(self.reports.categories_with_task_count()), 200

    def create_category(self):
        data = require_object(request.get_json(silent=True))
        if not data.get("name"):
            raise ValidationError("Nome é obrigatório")
        category = Category(
            name=require_text(data["name"], NAME_INVALID),
            description=optional_text(data.get("description", ""), DESCRIPTION_INVALID),
            color=optional_text(data.get("color", DEFAULT_COLOR), COLOR_INVALID),
        )
        category.save()
        return jsonify(category.to_dict()), 201

    def update_category(self, cat_id):
        category = _find_category(cat_id)
        data = require_object(request.get_json(silent=True))
        if "name" in data:
            if not isinstance(data["name"], str):  # null violava o NOT NULL e virava 500
                raise ValidationError("Nome é obrigatório")
            category.name = data["name"]
        if "description" in data:
            category.description = optional_text(data["description"], DESCRIPTION_INVALID)
        if "color" in data:
            category.color = optional_text(data["color"], COLOR_INVALID)
        category.save()
        return jsonify(category.to_dict()), 200

    def delete_category(self, cat_id):
        _find_category(cat_id).delete()  # o SQLAlchemy anula o category_id das tasks ligadas
        return jsonify({"message": "Categoria deletada"}), 200
