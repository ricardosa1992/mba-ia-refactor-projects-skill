from flask import Blueprint


def create_user_routes(controller, require_admin):
    bp = Blueprint("users", __name__)
    bp.get("/users")(require_admin(controller.list_users))
    bp.get("/users/<int:user_id>")(controller.get_user)
    bp.post("/users")(require_admin(controller.create_user))
    bp.put("/users/<int:user_id>")(require_admin(controller.update_user))
    bp.delete("/users/<int:user_id>")(require_admin(controller.delete_user))
    bp.get("/users/<int:user_id>/tasks")(controller.get_user_tasks)
    bp.post("/login")(controller.login)
    return bp
