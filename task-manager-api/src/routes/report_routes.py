from flask import Blueprint


def create_report_routes(controller, require_admin):
    bp = Blueprint("reports", __name__)
    bp.get("/reports/summary")(require_admin(controller.summary_report))
    bp.get("/reports/user/<int:user_id>")(require_admin(controller.user_report))
    return bp
