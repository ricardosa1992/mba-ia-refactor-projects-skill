import logging

logger = logging.getLogger(__name__)


class DevNotifier:
    """Notificador de desenvolvimento: registra no log em vez de enviar."""

    def __init__(self):
        logger.warning("SMTP_URL ausente: notificador de desenvolvimento ativo, nenhum email é enviado")

    def send(self, to, subject, body):
        logger.info("Email (dev): %s", subject)
