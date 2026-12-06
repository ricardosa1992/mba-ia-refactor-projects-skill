"""Tokens de acesso assinados com a SECRET_KEY (itsdangerous, que já vem com o Flask)."""
from itsdangerous import BadSignature, URLSafeTimedSerializer

TOKEN_MAX_AGE_SECONDS = 8 * 3600


class TokenService:
    def __init__(self, secret_key):
        self.serializer = URLSafeTimedSerializer(secret_key, salt="auth-token")

    def issue(self, user):
        return self.serializer.dumps({"id": user.id, "role": user.role})

    def verify(self, token):
        if not token:
            return None
        try:
            return self.serializer.loads(token, max_age=TOKEN_MAX_AGE_SECONDS)
        except BadSignature:  # inclui o token expirado
            return None
