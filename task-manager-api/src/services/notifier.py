"""Envio de email atrás de uma interface pequena: send(to, subject, body)."""
import smtplib
from email.message import EmailMessage
from urllib.parse import unquote, urlparse

from src.services.notifier_dev import DevNotifier

SMTP_TIMEOUT_SECONDS = 10
DEFAULT_SMTP_PORT = 587


class SmtpNotifier:
    def __init__(self, smtp_url, sender):
        url = urlparse(smtp_url)  # smtp://usuario:senha@host:587
        self.host = url.hostname
        self.port = url.port or DEFAULT_SMTP_PORT
        self.user = unquote(url.username) if url.username else None
        self.password = unquote(url.password) if url.password else None
        self.sender = sender

    def send(self, to, subject, body):
        message = EmailMessage()
        message["From"], message["To"], message["Subject"] = self.sender, to, subject
        message.set_content(body)
        with smtplib.SMTP(self.host, self.port, timeout=SMTP_TIMEOUT_SECONDS) as smtp:
            smtp.starttls()
            if self.user:
                smtp.login(self.user, self.password)
            smtp.send_message(message)


def create_notifier(settings):
    if settings.smtp_url:
        return SmtpNotifier(settings.smtp_url, settings.smtp_sender)
    if settings.app_env == "production":
        raise RuntimeError("SMTP_URL é obrigatório com APP_ENV=production")
    return DevNotifier()
