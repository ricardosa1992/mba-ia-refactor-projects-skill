from flask import Blueprint


def create_relatorio_routes(controller, require_admin):
    bp = Blueprint("relatorios", __name__)
    bp.get("/relatorios/vendas")(require_admin(controller.relatorio_vendas))
    return bp
