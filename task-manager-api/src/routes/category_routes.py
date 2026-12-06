from flask import Blueprint


def create_category_routes(controller, require_admin):
    bp = Blueprint("categories", __name__)
    bp.get("/categories")(controller.list_categories)
    bp.post("/categories")(controller.create_category)
    bp.put("/categories/<int:cat_id>")(controller.update_category)
    bp.delete("/categories/<int:cat_id>")(require_admin(controller.delete_category))
    return bp
