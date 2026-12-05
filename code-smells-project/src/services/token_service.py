"""Token de login assinado com a SECRET_KEY (itsdangerous, instalado com o Flask)."""
from itsdangerous import BadSignature, URLSafeTimedSerializer

TOKEN_MAX_AGE_SECONDS = 8 * 3600


class TokenService:
    def __init__(self, secret_key):
        self.serializer = URLSafeTimedSerializer(secret_key, salt="auth-token")

    def emitir(self, usuario):
        return self.serializer.dumps({"id": usuario["id"], "tipo": usuario["tipo"]})

    def verificar(self, token):
        try:
            return self.serializer.loads(token, max_age=TOKEN_MAX_AGE_SECONDS)
        except BadSignature:  # inclui o token expirado
            return None
