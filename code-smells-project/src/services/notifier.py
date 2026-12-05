"""Escolha da implementação de notificação pelo config.

Interface esperada pelo PedidoService: pedido_criado(pedido_id, usuario_id), pedido_aprovado(pedido_id),
pedido_cancelado(pedido_id). O projeto original não tinha canal real (só print); uma implementação real
(SMTP, SMS, push) entra aqui, escolhida por variável de ambiente, sem mudar o service.
"""
from src.services.notifier_dev import DevNotifier


def create_notifier(settings):
    return DevNotifier()
