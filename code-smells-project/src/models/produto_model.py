"""Acesso a dados e regras próprias da entidade produto."""
from src.database import get_connection, transaction

CATEGORIAS_VALIDAS = ["informatica", "moveis", "vestuario", "geral", "eletronicos", "livros"]
CATEGORIA_PADRAO = "geral"
NOME_MIN_CARACTERES = 2
NOME_MAX_CARACTERES = 200

PUBLIC_FIELDS = ("id", "nome", "descricao", "preco", "estoque", "categoria", "ativo", "criado_em")
_COLUNAS = ", ".join(PUBLIC_FIELDS)


def to_public(row):
    return {field: row[field] for field in PUBLIC_FIELDS}


def listar(paginacao=None):
    sql = f"SELECT {_COLUNAS} FROM produtos ORDER BY id"
    params = ()
    if paginacao:
        page, per_page = paginacao
        sql += " LIMIT ? OFFSET ?"
        params = (per_page, (page - 1) * per_page)
    return [to_public(row) for row in get_connection().execute(sql, params).fetchall()]


def buscar_por_id(produto_id):
    row = get_connection().execute(f"SELECT {_COLUNAS} FROM produtos WHERE id = ?", (produto_id,)).fetchone()
    return to_public(row) if row else None


def buscar_por_ids(produto_ids):
    """Um SELECT para todos os ids; a string recebe só placeholders."""
    if not produto_ids:
        return {}
    placeholders = ", ".join("?" * len(produto_ids))
    rows = get_connection().execute(
        f"SELECT {_COLUNAS} FROM produtos WHERE id IN ({placeholders})", tuple(produto_ids)
    ).fetchall()
    return {row["id"]: to_public(row) for row in rows}


def pesquisar(termo, categoria=None, preco_min=None, preco_max=None):
    sql = f"SELECT {_COLUNAS} FROM produtos WHERE 1=1"
    params = []
    if termo:
        sql += " AND (nome LIKE ? OR descricao LIKE ?)"
        params += [f"%{termo}%", f"%{termo}%"]
    if categoria:
        sql += " AND categoria = ?"
        params.append(categoria)
    if preco_min:
        sql += " AND preco >= ?"
        params.append(preco_min)
    if preco_max:
        sql += " AND preco <= ?"
        params.append(preco_max)
    sql += " ORDER BY id"
    return [to_public(row) for row in get_connection().execute(sql, params).fetchall()]


def criar(nome, descricao, preco, estoque, categoria):
    with transaction() as conn:
        cur = conn.execute(
            "INSERT INTO produtos (nome, descricao, preco, estoque, categoria) VALUES (?, ?, ?, ?, ?)",
            (nome, descricao, preco, estoque, categoria),
        )
    return cur.lastrowid


def atualizar(produto_id, nome, descricao, preco, estoque, categoria):
    with transaction() as conn:
        conn.execute(
            "UPDATE produtos SET nome = ?, descricao = ?, preco = ?, estoque = ?, categoria = ? WHERE id = ?",
            (nome, descricao, preco, estoque, categoria, produto_id),
        )


def deletar(produto_id):
    with transaction() as conn:
        conn.execute("DELETE FROM produtos WHERE id = ?", (produto_id,))


def baixar_estoque(produto_id, quantidade):
    """Baixa condicional: só grava se houver estoque; devolve se conseguiu."""
    with transaction() as conn:
        cur = conn.execute(
            "UPDATE produtos SET estoque = estoque - ? WHERE id = ? AND estoque >= ?",
            (quantidade, produto_id, quantidade),
        )
    return cur.rowcount == 1


def devolver_estoque(produto_id, quantidade):
    with transaction() as conn:
        conn.execute("UPDATE produtos SET estoque = estoque + ? WHERE id = ?", (quantidade, produto_id))


def contar():
    return get_connection().execute("SELECT COUNT(*) FROM produtos").fetchone()[0]


def apagar_todos():
    with transaction() as conn:
        conn.execute("DELETE FROM produtos")
