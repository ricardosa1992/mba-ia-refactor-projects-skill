from flask import Blueprint


def create_admin_routes(controller, require_admin):
    """POST /admin/query foi removida (SEC-01): executar SQL vindo do cliente não tem versão segura."""
    bp = Blueprint("admin", __name__)
    bp.post("/admin/reset-db")(require_admin(controller.reset_database))
    return bp
