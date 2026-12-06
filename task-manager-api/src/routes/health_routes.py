from flask import Blueprint


def create_health_routes(controller):
    bp = Blueprint("health", __name__)
    bp.get("/health")(controller.health)
    bp.get("/")(controller.index)
    return bp
