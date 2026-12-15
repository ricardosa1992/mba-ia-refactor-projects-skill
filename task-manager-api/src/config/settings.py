"""Única leitura do ambiente da aplicação."""
import logging
import os
import secrets
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parents[2]  # raiz do projeto
DEFAULT_DB_PATH = BASE_DIR / "instance" / "tasks.db"  # o mesmo arquivo que o original usava
DEFAULT_PER_PAGE = 20
MAX_PER_PAGE = 100

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class Settings:
    app_env: str
    secret_key: str
    database_url: str
    host: str
    port: int
    debug: bool
    cors_origins: str
    smtp_url: Optional[str]
    smtp_sender: str
    log_level: str
    seed_password: Optional[str]
    default_per_page: int = DEFAULT_PER_PAGE
    max_per_page: int = MAX_PER_PAGE

    @classmethod
    def from_env(cls):
        load_dotenv(BASE_DIR / ".env")  # só existe em desenvolvimento; o ambiente do processo tem prioridade
        app_env = os.environ.get("APP_ENV", "development")

        secret_key = os.environ.get("SECRET_KEY")
        if not secret_key:
            if app_env == "production":
                raise RuntimeError("SECRET_KEY é obrigatória com APP_ENV=production")
            secret_key = secrets.token_hex(32)
            logger.warning("SECRET_KEY ausente: usando chave aleatória deste processo (tokens expiram ao reiniciar)")

        return cls(
            app_env=app_env,
            secret_key=secret_key,
            database_url=os.environ.get("DATABASE_URL", f"sqlite:///{DEFAULT_DB_PATH.as_posix()}"),
            host=os.environ.get("HOST", "127.0.0.1"),
            port=int(os.environ.get("PORT", "5000")),
            debug=os.environ.get("APP_DEBUG") == "1",
            cors_origins=os.environ.get("CORS_ORIGINS", "*"),
            smtp_url=os.environ.get("SMTP_URL") or None,
            smtp_sender=os.environ.get("SMTP_SENDER", "no-reply@localhost"),
            log_level=os.environ.get("LOG_LEVEL", "INFO"),
            seed_password=os.environ.get("SEED_PASSWORD") or None,  # ausente: o seed gera senhas aleatórias
        )
