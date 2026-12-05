from flask import jsonify, request

from src.errors import ValidationError
from src.models import pedido_model
from src.validators import parse_int, parse_pagination, require_object

MSG_ITEM_INVALIDO = "Cada item precisa de produto_id e quantidade inteiros maiores que zero"


def _validar_itens(itens):
    if not isinstance(itens, list) or not itens:
        raise ValidationError("Pedido deve ter pelo menos 1 item")
    validados = []
    for item in itens:
        if not isinstance(item, dict):
            raise ValidationError(MSG_ITEM_INVALIDO)
        validados.append({
            "produto_id": parse_int(item.get("produto_id"), MSG_ITEM_INVALIDO, minimum=1),
            "quantidade": parse_int(item.get("quantidade"), MSG_ITEM_INVALIDO, minimum=1),
        })
    return validados


class PedidoController:
    def __init__(self, pedido_service, default_per_page, max_per_page):
        self.pedido_service = pedido_service
        self.default_per_page = default_per_page
        self.max_per_page = max_per_page

    def criar_pedido(self):
        dados = require_object(request.get_json(silent=True))
        if not dados.get("usuario_id"):
            raise ValidationError("Usuario ID é obrigatório")
        usuario_id = parse_int(dados["usuario_id"], "Usuario ID deve ser um número inteiro", minimum=1)
        itens = _validar_itens(dados.get("itens", []))
        resultado = self.pedido_service.criar_pedido(usuario_id, itens)
        return jsonify({"dados": resultado, "sucesso": True, "mensagem": "Pedido criado com sucesso"}), 201

    def listar_pedidos_usuario(self, usuario_id):
        return jsonify({"dados": pedido_model.listar(usuario_id=usuario_id), "sucesso": True}), 200

    def listar_todos_pedidos(self):
        paginacao = parse_pagination(request.args, self.default_per_page, self.max_per_page)
        return jsonify({"dados": pedido_model.listar(paginacao=paginacao), "sucesso": True}), 200

    def atualizar_status_pedido(self, pedido_id):
        dados = require_object(request.get_json(silent=True))
        novo_status = dados.get("status", "")
        if novo_status not in pedido_model.STATUS_VALIDOS:
            raise ValidationError("Status inválido")
        self.pedido_service.atualizar_status(pedido_id, novo_status)
        return jsonify({"sucesso": True, "mensagem": "Status atualizado"}), 200
