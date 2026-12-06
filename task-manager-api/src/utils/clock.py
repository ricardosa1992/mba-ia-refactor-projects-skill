from datetime import datetime, timezone


def utc_now():
    """UTC sem fuso, como o utcnow() devolvia: compatível com as datas que o SQLite já guarda."""
    return datetime.now(timezone.utc).replace(tzinfo=None)
