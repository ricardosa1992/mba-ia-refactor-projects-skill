import logging

from flask import jsonify, request

from src.errors import NotFoundError, ValidationError
from src.models import produto_model
from src.validators import (
    is_number,
    parse_int,
    parse_number,
    parse_optional_float,
    parse_pagination,
    require_object,
)

logger = logging.getLogger(__name__)

CAMPOS_OBRIGATORIOS = (("nome", "Nome é obrigatório"), ("preco", "Preço é obrigatório"), ("estoque", "Estoque é obrigatório"))


def validar_produto(dados):
    """Mesma validação para criar e atualizar, com as mensagens do original."""
    dados = require_object(dados)
    for campo, mensagem in CAMPOS_OBRIGATORIOS:
        if campo not in dados:
            raise ValidationError(mensagem)

    nome = dados["nome"]
    descricao = dados.get("descricao", "")
    categoria = dados.get("categoria", produto_model.CATEGORIA_PADRAO)
    if not isinstance(nome, str):
        raise ValidationError("Nome deve ser um texto")
    if not isinstance(descricao, str):
        raise ValidationError("Descrição deve ser um texto")
    preco = parse_number(dados["preco"], "Preço deve ser um número")
    if not is_number(dados["estoque"]):
        raise ValidationError("Estoque deve ser um número inteiro")
    estoque = parse_int(dados["estoque"], "Estoque deve ser um número inteiro")

    if preco < 0:
        raise ValidationError("Preço não pode ser negativo")
    if estoque < 0:
        raise ValidationError("Estoque não pode ser negativo")
    if len(nome) < produto_model.NOME_MIN_CARACTERES:
        raise ValidationError("Nome muito curto")
    if len(nome) > produto_model.NOME_MAX_CARACTERES:
        raise ValidationError("Nome muito longo")
    if categoria not in produto_model.CATEGORIAS_VALIDAS:
        raise ValidationError("Categoria inválida. Válidas: " + str(produto_model.CATEGORIAS_VALIDAS))
    return nome, descricao, preco, estoque, categoria


class ProdutoController:
    def __init__(self, produto_service, default_per_page, max_per_page):
        self.produto_service = produto_service
        self.default_per_page = default_per_page
        self.max_per_page = max_per_page

    def listar_produtos(self):
        paginacao = parse_pagination(request.args, self.default_per_page, self.max_per_page)
        produtos = produto_model.listar(paginacao)
        logger.info("Listando %s produtos", len(produtos))
        return jsonify({"dados": produtos, "sucesso": True}), 200

    def buscar_produto(self, produto_id):
        produto = produto_model.buscar_por_id(produto_id)
        if produto is None:
            raise NotFoundError("Produto não encontrado")
        return jsonify({"dados": produto, "sucesso": True}), 200

    def buscar_produtos(self):
        termo = request.args.get("q", "")
        categoria = request.args.get("categoria")
        preco_min = parse_optional_float(request.args.get("preco_min"), "preco_min")
        preco_max = parse_optional_float(request.args.get("preco_max"), "preco_max")
        resultados = produto_model.pesquisar(termo, categoria, preco_min, preco_max)
        return jsonify({"dados": resultados, "total": len(resultados), "sucesso": True}), 200

    def criar_produto(self):
        produto_id = produto_model.criar(*validar_produto(request.get_json(silent=True)))
        logger.info("Produto criado com ID: %s", produto_id)
        return jsonify({"dados": {"id": produto_id}, "sucesso": True, "mensagem": "Produto criado"}), 201

    def atualizar_produto(self, produto_id):
        if produto_model.buscar_por_id(produto_id) is None:
            raise NotFoundError("Produto não encontrado")
        produto_model.atualizar(produto_id, *validar_produto(request.get_json(silent=True)))
        return jsonify({"sucesso": True, "mensagem": "Produto atualizado"}), 200

    def deletar_produto(self, produto_id):
        self.produto_service.remover(produto_id)
        logger.info("Produto %s deletado", produto_id)
        return jsonify({"sucesso": True, "mensagem": "Produto deletado"}), 200
