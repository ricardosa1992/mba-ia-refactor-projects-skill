from flask import jsonify

from src.models import pedido_model, produto_model, usuario_model

VERSAO_API = "1.0.0"


class SistemaController:
    def __init__(self, app_env):
        self.app_env = app_env

    def index(self):
        return jsonify({
            "mensagem": "Bem-vindo à API da Loja",
            "versao": VERSAO_API,
            "endpoints": {
                "produtos": "/produtos",
                "usuarios": "/usuarios",
                "pedidos": "/pedidos",
                "login": "/login",
                "relatorios": "/relatorios/vendas",
                "health": "/health",
            },
        })

    def health_check(self):
        """Só o que não é sensível: sem chave, caminho do banco ou flag de debug."""
        return jsonify({
            "status": "ok",
            "database": "connected",
            "counts": {
                "produtos": produto_model.contar(),
                "usuarios": usuario_model.contar(),
                "pedidos": pedido_model.contar(),
            },
            "versao": VERSAO_API,
            "ambiente": self.app_env,
        }), 200
