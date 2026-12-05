"""Composition root: lê o config, abre o banco e liga models, services, controllers, rotas e middlewares."""
import logging

from flask import Flask
from flask_cors import CORS

from src import database
from src.config.settings import Settings
from src.controllers.admin_controller import AdminController
from src.controllers.pedido_controller import PedidoController
from src.controllers.produto_controller import ProdutoController
from src.controllers.relatorio_controller import RelatorioController
from src.controllers.sistema_controller import SistemaController
from src.controllers.usuario_controller import UsuarioController
from src.middlewares.auth import make_require_admin
from src.middlewares.error_handler import register_error_handlers
from src.models.usuario_model import TIPO_ADMIN
from src.routes.admin_routes import create_admin_routes
from src.routes.pedido_routes import create_pedido_routes
from src.routes.produto_routes import create_produto_routes
from src.routes.relatorio_routes import create_relatorio_routes
from src.routes.sistema_routes import create_sistema_routes
from src.routes.usuario_routes import create_usuario_routes
from src.services.admin_service import AdminService
from src.services.notifier import create_notifier
from src.services.pedido_service import PedidoService
from src.services.produto_service import ProdutoService
from src.services.token_service import TokenService

logger = logging.getLogger(__name__)


def configure_logging(level="INFO"):
    logging.basicConfig(format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    logging.getLogger().setLevel(level)


def create_app(settings=None):
    configure_logging()  # antes do config, para os avisos dele aparecerem
    settings = settings or Settings.from_env()
    configure_logging(settings.log_level)

    app = Flask(__name__)
    app.config["SECRET_KEY"] = settings.secret_key
    CORS(app)
    database.init_app(app, settings.db_path, settings.seed_password)

    tokens = TokenService(settings.secret_key)
    require_admin = make_require_admin(tokens, settings.admin_token, TIPO_ADMIN)
    if not settings.admin_token:
        logger.warning("ADMIN_TOKEN ausente: rotas administrativas aceitam só token de login de usuário admin")

    pedido_service = PedidoService(create_notifier(settings))
    per_page = (settings.default_per_page, settings.max_per_page)

    app.register_blueprint(create_sistema_routes(SistemaController(settings.app_env)))
    app.register_blueprint(create_produto_routes(ProdutoController(ProdutoService(), *per_page), require_admin))
    app.register_blueprint(create_usuario_routes(UsuarioController(tokens, *per_page), require_admin))
    app.register_blueprint(create_pedido_routes(PedidoController(pedido_service, *per_page), require_admin))
    app.register_blueprint(create_relatorio_routes(RelatorioController(pedido_service), require_admin))
    app.register_blueprint(create_admin_routes(AdminController(AdminService()), require_admin))

    register_error_handlers(app)
    return app
