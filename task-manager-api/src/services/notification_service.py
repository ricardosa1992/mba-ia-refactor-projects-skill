"""Mensagens de notificação de tasks; o envio é feito pelo notificador injetado."""
import logging
import smtplib

logger = logging.getLogger(__name__)


class NotificationService:
    def __init__(self, notifier):
        self.notifier = notifier

    def notify_task_assigned(self, user, task):
        subject = f"Nova task atribuída: {task.title}"
        body = (
            f"Olá {user.name},\n\nA task '{task.title}' foi atribuída a você.\n\n"
            f"Prioridade: {task.priority}\nStatus: {task.status}"
        )
        self._send(user.email, subject, body)

    def _send(self, to, subject, body):
        try:
            self.notifier.send(to, subject, body)
        except (OSError, smtplib.SMTPException):
            # a notificação é opcional: a operação que a disparou continua válida
            logger.exception("Notificação não enviada: %s", subject)
