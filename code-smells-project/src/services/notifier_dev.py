"""Notificador de desenvolvimento: registra no log as notificações que o original simulava com print."""
import logging

logger = logging.getLogger(__name__)


class DevNotifier:
    def __init__(self):
        logger.warning("Notificador de desenvolvimento ativo: email, SMS e push só são registrados no log")

    def pedido_criado(self, pedido_id, usuario_id):
        logger.info("Email (dev): pedido %s criado para o usuário %s", pedido_id, usuario_id)
        logger.info("SMS (dev): pedido %s recebido", pedido_id)
        logger.info("Push (dev): novo pedido %s recebido pelo sistema", pedido_id)

    def pedido_aprovado(self, pedido_id):
        logger.info("Notificação (dev): pedido %s aprovado, preparar envio", pedido_id)

    def pedido_cancelado(self, pedido_id):
        logger.info("Notificação (dev): pedido %s cancelado, estoque devolvido", pedido_id)
