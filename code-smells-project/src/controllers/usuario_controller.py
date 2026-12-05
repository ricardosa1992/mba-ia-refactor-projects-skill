import logging

from flask import jsonify, request

from src.errors import NotFoundError, UnauthorizedError, ValidationError
from src.models import usuario_model
from src.validators import parse_pagination, require_object

logger = logging.getLogger(__name__)


def _texto(dados, campo):
    valor = dados.get(campo, "")
    return valor if isinstance(valor, str) else ""


class UsuarioController:
    def __init__(self, token_service, default_per_page, max_per_page):
        self.token_service = token_service
        self.default_per_page = default_per_page
        self.max_per_page = max_per_page

    def listar_usuarios(self):
        paginacao = parse_pagination(request.args, self.default_per_page, self.max_per_page)
        return jsonify({"dados": usuario_model.listar(paginacao), "sucesso": True}), 200

    def buscar_usuario(self, usuario_id):
        usuario = usuario_model.buscar_por_id(usuario_id)
        if usuario is None:
            raise NotFoundError("Usuário não encontrado")
        return jsonify({"dados": usuario, "sucesso": True}), 200

    def criar_usuario(self):
        dados = require_object(request.get_json(silent=True))
        nome, email, senha = _texto(dados, "nome"), _texto(dados, "email"), _texto(dados, "senha")
        if not nome or not email or not senha:
            raise ValidationError("Nome, email e senha são obrigatórios")
        if len(senha) < usuario_model.SENHA_MIN_CARACTERES:
            raise ValidationError(f"A senha deve ter pelo menos {usuario_model.SENHA_MIN_CARACTERES} caracteres")
        usuario_id = usuario_model.criar(nome, email, senha)  # o tipo nunca vem do body
        logger.info("Usuário criado: id %s", usuario_id)
        return jsonify({"dados": {"id": usuario_id}, "sucesso": True}), 201

    def login(self):
        dados = request.get_json(silent=True)
        dados = dados if isinstance(dados, dict) else {}
        email, senha = _texto(dados, "email"), _texto(dados, "senha")
        if not email or not senha:
            raise ValidationError("Email e senha são obrigatórios")
        usuario = usuario_model.autenticar(email, senha)
        if usuario is None:
            logger.info("Login recusado")
            raise UnauthorizedError("Email ou senha inválidos")
        logger.info("Login bem-sucedido: usuário %s", usuario["id"])
        return jsonify({
            "dados": usuario,
            "sucesso": True,
            "mensagem": "Login OK",
            "token": self.token_service.emitir(usuario),
        }), 200
