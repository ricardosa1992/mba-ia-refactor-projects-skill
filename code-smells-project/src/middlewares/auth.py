"""Autenticação por Bearer token: token de login assinado (usuário admin) ou ADMIN_TOKEN do ambiente."""
import functools
import hmac

from flask import g, request

from src.errors import ForbiddenError, UnauthorizedError


def bearer_token():
    scheme, _, token = request.headers.get("Authorization", "").partition(" ")
    return token.strip() if scheme.lower() == "bearer" else ""


def make_require_admin(token_service, admin_token, tipo_admin):
    """Fail closed: sem ADMIN_TOKEN configurado, só um token de login de admin entra."""

    def require_admin(view):
        @functools.wraps(view)  # preserva o nome: o Flask usa como endpoint
        def wrapper(*args, **kwargs):
            token = bearer_token()
            if not token:
                raise UnauthorizedError("Autenticação obrigatória")
            if admin_token and hmac.compare_digest(token.encode(), admin_token.encode()):
                g.current_user = {"id": None, "tipo": tipo_admin}
                return view(*args, **kwargs)
            claims = token_service.verificar(token)
            if claims is None:
                raise UnauthorizedError("Token inválido ou expirado")
            if claims.get("tipo") != tipo_admin:
                raise ForbiddenError("Acesso restrito a administradores")
            g.current_user = claims
            return view(*args, **kwargs)

        return wrapper

    return require_admin
