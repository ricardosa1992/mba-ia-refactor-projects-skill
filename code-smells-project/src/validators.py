"""Validação de entrada usada pelos controllers."""
from src.errors import ValidationError

MSG_DADOS_INVALIDOS = "Dados inválidos"


def require_object(data):
    if not isinstance(data, dict) or not data:
        raise ValidationError(MSG_DADOS_INVALIDOS)
    return data


def is_number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def parse_number(value, message):
    if is_number(value):
        return value
    raise ValidationError(message)


def parse_int(value, message, minimum=None):
    if isinstance(value, bool):
        raise ValidationError(message)
    if isinstance(value, float) and value.is_integer():
        value = int(value)
    if isinstance(value, str):
        try:
            value = int(value)
        except ValueError:
            raise ValidationError(message) from None
    if not isinstance(value, int) or (minimum is not None and value < minimum):
        raise ValidationError(message)
    return value


def parse_optional_float(raw, field):
    if raw in (None, ""):
        return None
    try:
        return float(raw)
    except ValueError:
        raise ValidationError(f"{field} deve ser um número") from None


def parse_pagination(args, default_per_page, max_per_page):
    """Paginação opcional: sem ?page, devolve None e a listagem é a completa, como no original."""
    if args.get("page") is None:
        return None
    page = parse_int(args.get("page"), "page deve ser um inteiro maior que zero", minimum=1)
    per_page = parse_int(args.get("per_page", default_per_page), "per_page deve ser um inteiro maior que zero", minimum=1)
    return page, min(per_page, max_per_page)
