from flask import Blueprint


def create_pedido_routes(controller, require_admin):
    bp = Blueprint("pedidos", __name__)
    bp.post("/pedidos")(controller.criar_pedido)
    bp.get("/pedidos")(require_admin(controller.listar_todos_pedidos))
    bp.get("/pedidos/usuario/<int:usuario_id>")(controller.listar_pedidos_usuario)
    bp.put("/pedidos/<int:pedido_id>/status")(require_admin(controller.atualizar_status_pedido))
    return bp
