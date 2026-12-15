"""Validação de entrada compartilhada pelos controllers."""
from datetime import datetime

from src.errors import ValidationError

INVALID_BODY_MESSAGE = "Dados inválidos"


def require_object(data):
    """Body ausente, vazio, inválido ou que não é objeto: a mesma resposta 400 do original."""
    if not isinstance(data, dict) or not data:
        raise ValidationError(INVALID_BODY_MESSAGE)
    return data


def require_text(value, message):
    """Texto obrigatório: outro tipo chegaria ao banco e viraria 500."""
    if not isinstance(value, str):
        raise ValidationError(message)
    return value


def optional_text(value, message):
    """Texto opcional: null continua aceito, como nas colunas que o permitem."""
    if value is not None and not isinstance(value, str):
        raise ValidationError(message)
    return value


def parse_int(value, message):
    if isinstance(value, bool):
        raise ValidationError(message)
    try:
        return int(value)
    except (TypeError, ValueError):
        raise ValidationError(message) from None


def parse_optional_query_int(args, name):
    raw = args.get(name, "")
    if raw == "":
        return None
    return parse_int(raw, f"{name} deve ser um número inteiro")


def parse_date(value, date_format, message):
    if not isinstance(value, str):
        raise ValidationError(message)
    try:
        return datetime.strptime(value, date_format)
    except ValueError:
        raise ValidationError(message) from None


def parse_pagination(args, default_per_page, max_per_page):
    """Paginação opcional: sem ?page, devolve (None, None) e a resposta é a lista completa."""
    page = parse_optional_query_int(args, "page")
    if page is None:
        return None, None
    per_page = parse_optional_query_int(args, "per_page") or default_per_page
    return max(page, 1), min(max(per_page, 1), max_per_page)
