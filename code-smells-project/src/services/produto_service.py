"""Remoção de produto: depende dos itens de pedido, por isso não fica só no model."""
from src.database import transaction
from src.errors import ConflictError, NotFoundError
from src.models import pedido_model, produto_model


class ProdutoService:
    def remover(self, produto_id):
        with transaction():
            if produto_model.buscar_por_id(produto_id) is None:
                raise NotFoundError("Produto não encontrado")
            if pedido_model.produto_tem_pedidos(produto_id):
                raise ConflictError("Produto possui pedidos e não pode ser removido")
            produto_model.deletar(produto_id)
