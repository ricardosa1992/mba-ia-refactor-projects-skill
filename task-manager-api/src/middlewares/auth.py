"""Autenticação por token assinado (emitido no login) e autorização por papel."""
import functools

from flask import g, request

from src.errors import ForbiddenError, UnauthorizedError


def bearer_token():
    scheme, _, token = request.headers.get("Authorization", "").partition(" ")
    return token.strip() if scheme.lower() == "bearer" else ""


def make_require_role(token_service, *roles):
    def decorator(view):
        @functools.wraps(view)  # preserva o nome: o Flask o usa como endpoint
        def wrapper(*args, **kwargs):
            claims = token_service.verify(bearer_token())
            if claims is None:
                raise UnauthorizedError("Token inválido ou ausente")
            if roles and claims.get("role") not in roles:
                raise ForbiddenError("Acesso negado")
            g.current_user = claims
            return view(*args, **kwargs)
        return wrapper
    return decorator
