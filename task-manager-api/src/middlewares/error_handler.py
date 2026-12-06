"""Handler central: todo erro sai como {"error": "<mensagem>"}, o formato do original."""
import logging

from flask import jsonify
from werkzeug.exceptions import HTTPException

from src.errors import AppError

ERROR_KEY = "error"
logger = logging.getLogger(__name__)


def register_error_handlers(app):
    @app.errorhandler(AppError)
    def handle_app_error(err):
        return jsonify({ERROR_KEY: err.message}), err.status_code

    @app.errorhandler(HTTPException)
    def handle_http_error(err):
        return jsonify({ERROR_KEY: err.description}), err.code

    @app.errorhandler(Exception)
    def handle_unexpected(err):
        logger.exception("Erro não tratado")
        return jsonify({ERROR_KEY: "Erro interno"}), 500
