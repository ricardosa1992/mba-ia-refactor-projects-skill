from flask import jsonify


class RelatorioController:
    def __init__(self, pedido_service):
        self.pedido_service = pedido_service

    def relatorio_vendas(self):
        return jsonify({"dados": self.pedido_service.relatorio_vendas(), "sucesso": True}), 200
