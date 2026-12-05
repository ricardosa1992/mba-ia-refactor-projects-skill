from flask import Blueprint


def create_usuario_routes(controller, require_admin):
    bp = Blueprint("usuarios", __name__)
    bp.get("/usuarios")(require_admin(controller.listar_usuarios))
    bp.get("/usuarios/<int:usuario_id>")(controller.buscar_usuario)
    bp.post("/usuarios")(controller.criar_usuario)
    bp.post("/login")(controller.login)
    return bp
