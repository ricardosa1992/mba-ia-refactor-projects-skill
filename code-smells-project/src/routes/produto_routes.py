from flask import Blueprint


def create_produto_routes(controller, require_admin):
    bp = Blueprint("produtos", __name__)
    bp.get("/produtos")(controller.listar_produtos)
    bp.get("/produtos/busca")(controller.buscar_produtos)
    bp.get("/produtos/<int:produto_id>")(controller.buscar_produto)
    bp.post("/produtos")(require_admin(controller.criar_produto))
    bp.put("/produtos/<int:produto_id>")(require_admin(controller.atualizar_produto))
    bp.delete("/produtos/<int:produto_id>")(require_admin(controller.deletar_produto))
    return bp
