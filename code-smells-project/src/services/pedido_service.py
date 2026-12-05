"""Regras de pedido que envolvem várias tabelas: criação, mudança de status e relatório de vendas."""
import logging

from src.database import transaction
from src.errors import ConflictError, NotFoundError, ValidationError
from src.models import pedido_model, produto_model, usuario_model

logger = logging.getLogger(__name__)

# Faixas de desconto do relatório, da maior para a menor (mesma conta do original: faturamento * taxa)
FAIXAS_DESCONTO = ((10000, 0.1), (5000, 0.05), (1000, 0.02))
CASAS_DECIMAIS = 2


def calcular_desconto(faturamento):
    for limite, taxa in FAIXAS_DESCONTO:
        if faturamento > limite:
            return faturamento * taxa
    return 0


class PedidoService:
    def __init__(self, notifier):
        self.notifier = notifier

    def criar_pedido(self, usuario_id, itens):
        """Valida, grava pedido e itens e baixa o estoque numa única transação."""
        if not usuario_model.existe(usuario_id):
            raise ValidationError("Usuário " + str(usuario_id) + " não encontrado")
        with transaction():
            produtos = produto_model.buscar_por_ids(sorted({item["produto_id"] for item in itens}))
            total = 0
            for item in itens:
                produto = produtos.get(item["produto_id"])
                if produto is None:
                    raise ValidationError("Produto " + str(item["produto_id"]) + " não encontrado")
                if produto["estoque"] < item["quantidade"]:
                    raise ValidationError("Estoque insuficiente para " + produto["nome"])
                total = total + (produto["preco"] * item["quantidade"])

            pedido_id = pedido_model.criar(usuario_id, total)
            for item in itens:
                produto = produtos[item["produto_id"]]
                if not produto_model.baixar_estoque(produto["id"], item["quantidade"]):
                    raise ValidationError("Estoque insuficiente para " + produto["nome"])  # rollback de tudo
                pedido_model.adicionar_item(pedido_id, produto["id"], item["quantidade"], produto["preco"])

        logger.info("Pedido %s criado para o usuário %s", pedido_id, usuario_id)
        self.notifier.pedido_criado(pedido_id, usuario_id)
        return {"pedido_id": pedido_id, "total": total}

    def atualizar_status(self, pedido_id, novo_status):
        """Muda o status; cancelar devolve o estoque, e sair do cancelamento volta a baixá-lo."""
        with transaction():
            pedido = pedido_model.buscar_por_id(pedido_id)
            if pedido is None:
                raise NotFoundError("Pedido não encontrado")
            status_atual = pedido["status"]
            if novo_status == pedido_model.STATUS_CANCELADO and status_atual != pedido_model.STATUS_CANCELADO:
                for item in pedido_model.itens_do_pedido(pedido_id):
                    produto_model.devolver_estoque(item["produto_id"], item["quantidade"])
            elif status_atual == pedido_model.STATUS_CANCELADO and novo_status != pedido_model.STATUS_CANCELADO:
                for item in pedido_model.itens_do_pedido(pedido_id):
                    if not produto_model.baixar_estoque(item["produto_id"], item["quantidade"]):
                        raise ConflictError("Estoque insuficiente para reativar o pedido")
            pedido_model.atualizar_status(pedido_id, novo_status)

        if novo_status == pedido_model.STATUS_APROVADO:
            self.notifier.pedido_aprovado(pedido_id)
        elif novo_status == pedido_model.STATUS_CANCELADO:
            self.notifier.pedido_cancelado(pedido_id)

    def relatorio_vendas(self):
        resumo = pedido_model.resumo_vendas()
        faturamento = resumo["faturamento"]
        total_pedidos = resumo["total_pedidos"]
        desconto = calcular_desconto(faturamento)
        return {
            "total_pedidos": total_pedidos,
            "faturamento_bruto": round(faturamento, CASAS_DECIMAIS),
            "desconto_aplicavel": round(desconto, CASAS_DECIMAIS),
            "faturamento_liquido": round(faturamento - desconto, CASAS_DECIMAIS),
            "pedidos_pendentes": resumo["pendentes"],
            "pedidos_aprovados": resumo["aprovados"],
            "pedidos_cancelados": resumo["cancelados"],
            "ticket_medio": round(faturamento / total_pedidos, CASAS_DECIMAIS) if total_pedidos > 0 else 0,
        }
