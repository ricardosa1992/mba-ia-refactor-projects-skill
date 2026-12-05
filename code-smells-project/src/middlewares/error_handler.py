"""Handler central de erros, no formato do original: {"erro": <mensagem>, "sucesso": false}."""
import logging

from flask import jsonify
from werkzeug.exceptions import HTTPException

from src.errors import AppError

ERROR_KEY = "erro"
MENSAGEM_ERRO_INTERNO = "Erro interno do servidor"

logger = logging.getLogger(__name__)


def _resposta(mensagem, status):
    return jsonify({ERROR_KEY: mensagem, "sucesso": False}), status


def register_error_handlers(app):
    @app.errorhandler(AppError)
    def handle_app_error(err):
        return _resposta(err.message, err.status_code)

    @app.errorhandler(HTTPException)
    def handle_http_error(err):
        return _resposta(err.description, err.code)

    @app.errorhandler(Exception)
    def handle_unexpected(err):
        logger.exception("Erro não tratado")
        return _resposta(MENSAGEM_ERRO_INTERNO, 500)
