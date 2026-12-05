"""Operações administrativas que atravessam todas as tabelas."""
import logging

from src.database import transaction
from src.models import pedido_model, produto_model, usuario_model

logger = logging.getLogger(__name__)


class AdminService:
    def resetar_banco(self):
        """Apaga itens, pedidos, produtos e usuários, nessa ordem, tudo ou nada."""
        with transaction():
            pedido_model.apagar_todos()
            produto_model.apagar_todos()
            usuario_model.apagar_todos()
        logger.warning("Banco de dados resetado por rota administrativa")
