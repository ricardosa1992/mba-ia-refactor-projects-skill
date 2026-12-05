"""Única leitura do ambiente. As demais camadas recebem os valores pelo composition root."""
import logging
import os
import secrets
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

BASE_DIR = Path(__file__).resolve().parents[2]  # raiz do projeto
DEFAULT_DB_PATH = BASE_DIR / "loja.db"  # o mesmo banco do projeto original
DEFAULT_PER_PAGE = 20
MAX_PER_PAGE = 100

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class Settings:
    app_env: str
    secret_key: str
    db_path: str
    host: str
    port: int
    debug: bool
    admin_token: Optional[str]
    seed_password: Optional[str]
    log_level: str
    default_per_page: int
    max_per_page: int

    @classmethod
    def from_env(cls):
        secret_key = os.environ.get("SECRET_KEY")
        if not secret_key:
            secret_key = secrets.token_hex(32)
            logger.warning("SECRET_KEY ausente: usando chave aleatória deste processo (tokens expiram ao reiniciar)")
        db_path = Path(os.environ.get("DB_PATH") or DEFAULT_DB_PATH)
        if not db_path.is_absolute():
            db_path = BASE_DIR / db_path
        return cls(
            app_env=os.environ.get("APP_ENV", "development"),
            secret_key=secret_key,
            db_path=str(db_path),
            host=os.environ.get("HOST", "127.0.0.1"),
            port=int(os.environ.get("PORT", "5000")),
            debug=os.environ.get("APP_DEBUG") == "1",
            admin_token=os.environ.get("ADMIN_TOKEN") or None,
            seed_password=os.environ.get("SEED_PASSWORD") or None,
            log_level=os.environ.get("LOG_LEVEL", "INFO"),
            default_per_page=DEFAULT_PER_PAGE,
            max_per_page=MAX_PER_PAGE,
        )
