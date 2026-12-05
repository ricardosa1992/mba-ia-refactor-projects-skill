"""Acesso a dados e regras próprias da entidade usuário (inclui o hash de senha)."""
import hmac

from werkzeug.security import check_password_hash, generate_password_hash

from src.database import get_connection, transaction

TIPO_CLIENTE = "cliente"
TIPO_ADMIN = "admin"
SENHA_MIN_CARACTERES = 8
_PREFIXOS_HASH = ("scrypt:", "pbkdf2:")

PUBLIC_FIELDS = ("id", "nome", "email", "tipo", "criado_em")  # a senha nunca sai
LOGIN_FIELDS = ("id", "nome", "email", "tipo")  # os campos que o login original devolvia
_COLUNAS = ", ".join(PUBLIC_FIELDS)


def to_public(row):
    return {field: row[field] for field in PUBLIC_FIELDS}


def to_login(row):
    return {field: row[field] for field in LOGIN_FIELDS}


def listar(paginacao=None):
    sql = f"SELECT {_COLUNAS} FROM usuarios ORDER BY id"
    params = ()
    if paginacao:
        page, per_page = paginacao
        sql += " LIMIT ? OFFSET ?"
        params = (per_page, (page - 1) * per_page)
    return [to_public(row) for row in get_connection().execute(sql, params).fetchall()]


def buscar_por_id(usuario_id):
    row = get_connection().execute(f"SELECT {_COLUNAS} FROM usuarios WHERE id = ?", (usuario_id,)).fetchone()
    return to_public(row) if row else None


def existe(usuario_id):
    return get_connection().execute("SELECT 1 FROM usuarios WHERE id = ?", (usuario_id,)).fetchone() is not None


def criar(nome, email, senha, tipo=TIPO_CLIENTE):
    with transaction() as conn:
        cur = conn.execute(
            "INSERT INTO usuarios (nome, email, senha, tipo) VALUES (?, ?, ?, ?)",
            (nome, email, generate_password_hash(senha), tipo),
        )
    return cur.lastrowid


def _regravar_senha(usuario_id, senha):
    with transaction() as conn:
        conn.execute("UPDATE usuarios SET senha = ? WHERE id = ?", (generate_password_hash(senha), usuario_id))


def autenticar(email, senha):
    """Busca pelo email e confere a senha no código; senhas antigas em texto puro migram no login."""
    rows = get_connection().execute(
        "SELECT id, nome, email, tipo, senha FROM usuarios WHERE email = ? ORDER BY id", (email,)
    ).fetchall()
    for row in rows:  # o email não é único na tabela original: vale o primeiro com a senha certa
        armazenada = row["senha"] or ""
        if armazenada.startswith(_PREFIXOS_HASH):
            if check_password_hash(armazenada, senha):
                return to_login(row)
        elif armazenada and _confere_formato_legado(armazenada, senha):
            _regravar_senha(row["id"], senha)
            return to_login(row)
    return None


def _confere_formato_legado(armazenada, senha):
    """O original gravava a senha em texto puro: só serve para conferir e regravar com hash."""
    return hmac.compare_digest(armazenada.encode(), senha.encode())


def contar():
    return get_connection().execute("SELECT COUNT(*) FROM usuarios").fetchone()[0]


def apagar_todos():
    with transaction() as conn:
        conn.execute("DELETE FROM usuarios")
