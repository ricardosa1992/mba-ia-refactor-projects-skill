"""Composition root: o único módulo que conhece todas as camadas."""
import logging

from flask import Flask
from flask_cors import CORS

from src import database
from src.config.settings import Settings
from src.controllers.category_controller import CategoryController
from src.controllers.health_controller import HealthController
from src.controllers.report_controller import ReportController
from src.controllers.task_controller import TaskController
from src.controllers.user_controller import UserController
from src.middlewares.auth import make_require_role
from src.middlewares.error_handler import register_error_handlers
from src.models.user import ROLE_ADMIN
from src.routes.category_routes import create_category_routes
from src.routes.health_routes import create_health_routes
from src.routes.report_routes import create_report_routes
from src.routes.task_routes import create_task_routes
from src.routes.user_routes import create_user_routes
from src.services.notification_service import NotificationService
from src.services.notifier import create_notifier
from src.services.report_service import ReportService
from src.services.task_service import TaskService
from src.services.token_service import TokenService


def configure_logging(level):
    logging.basicConfig(level=level, format="%(asctime)s %(levelname)s %(name)s: %(message)s", force=True)


def create_app(settings=None):
    settings = settings or Settings.from_env()
    configure_logging(settings.log_level)

    app = Flask(__name__)
    app.config["SECRET_KEY"] = settings.secret_key
    CORS(app, origins=settings.cors_origins)
    database.init_app(app, settings.database_url)

    tokens = TokenService(settings.secret_key)
    require_admin = make_require_role(tokens, ROLE_ADMIN)
    reports = ReportService()
    tasks = TaskService(NotificationService(create_notifier(settings)))
    pagination = (settings.default_per_page, settings.max_per_page)

    app.register_blueprint(create_health_routes(HealthController()))
    app.register_blueprint(create_task_routes(TaskController(tasks, reports, *pagination), require_admin))
    app.register_blueprint(create_user_routes(UserController(tokens, *pagination), require_admin))
    app.register_blueprint(create_category_routes(CategoryController(reports), require_admin))
    app.register_blueprint(create_report_routes(ReportController(reports), require_admin))

    register_error_handlers(app)
    return app
