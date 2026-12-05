from flask import Blueprint


def create_sistema_routes(controller):
    bp = Blueprint("sistema", __name__)
    bp.get("/")(controller.index)
    bp.get("/health")(controller.health_check)
    return bp
