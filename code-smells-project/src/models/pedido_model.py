"""Acesso a dados da entidade pedido e dos itens do pedido."""
from src.database import get_connection, transaction

STATUS_PENDENTE = "pendente"
STATUS_APROVADO = "aprovado"
STATUS_ENVIADO = "enviado"
STATUS_ENTREGUE = "entregue"
STATUS_CANCELADO = "cancelado"
STATUS_VALIDOS = (STATUS_PENDENTE, STATUS_APROVADO, STATUS_ENVIADO, STATUS_ENTREGUE, STATUS_CANCELADO)

NOME_PRODUTO_DESCONHECIDO = "Desconhecido"

PUBLIC_FIELDS = ("id", "usuario_id", "status", "total", "criado_em")
_COLUNAS = ", ".join(PUBLIC_FIELDS)


def _serializar_item(row):
    return {
        "produto_id": row["produto_id"],
        "produto_nome": row["produto_nome"] if row["produto_nome"] is not None else NOME_PRODUTO_DESCONHECIDO,
        "quantidade": row["quantidade"],
        "preco_unitario": row["preco_unitario"],
    }


def listar(usuario_id=None, paginacao=None):
    """Pedidos com os itens em 2 queries, qualquer que seja o número de pedidos."""
    filtro, params = ("WHERE usuario_id = ?", [usuario_id]) if usuario_id is not None else ("", [])
    sql = f"SELECT {_COLUNAS} FROM pedidos {filtro} ORDER BY id"
    if paginacao:
        page, per_page = paginacao
        sql += " LIMIT ? OFFSET ?"
        params += [per_page, (page - 1) * per_page]
    conn = get_connection()
    pedidos = [{**{f: row[f] for f in PUBLIC_FIELDS}, "itens": []} for row in conn.execute(sql, params).fetchall()]
    if not pedidos:
        return []
    por_id = {pedido["id"]: pedido for pedido in pedidos}
    placeholders = ", ".join("?" * len(por_id))
    itens = conn.execute(
        "SELECT ip.pedido_id, ip.produto_id, ip.quantidade, ip.preco_unitario, p.nome AS produto_nome"
        " FROM itens_pedido ip LEFT JOIN produtos p ON p.id = ip.produto_id"
        f" WHERE ip.pedido_id IN ({placeholders}) ORDER BY ip.id",
        tuple(por_id),
    ).fetchall()
    for item in itens:
        por_id[item["pedido_id"]]["itens"].append(_serializar_item(item))
    return pedidos


def buscar_por_id(pedido_id):
    row = get_connection().execute(f"SELECT {_COLUNAS} FROM pedidos WHERE id = ?", (pedido_id,)).fetchone()
    return {f: row[f] for f in PUBLIC_FIELDS} if row else None


def itens_do_pedido(pedido_id):
    return get_connection().execute(
        "SELECT produto_id, quantidade FROM itens_pedido WHERE pedido_id = ? ORDER BY id", (pedido_id,)
    ).fetchall()


def criar(usuario_id, total):
    with transaction() as conn:
        cur = conn.execute(
            "INSERT INTO pedidos (usuario_id, status, total) VALUES (?, ?, ?)",
            (usuario_id, STATUS_PENDENTE, total),
        )
    return cur.lastrowid


def adicionar_item(pedido_id, produto_id, quantidade, preco_unitario):
    with transaction() as conn:
        conn.execute(
            "INSERT INTO itens_pedido (pedido_id, produto_id, quantidade, preco_unitario) VALUES (?, ?, ?, ?)",
            (pedido_id, produto_id, quantidade, preco_unitario),
        )


def atualizar_status(pedido_id, status):
    with transaction() as conn:
        conn.execute("UPDATE pedidos SET status = ? WHERE id = ?", (status, pedido_id))


def produto_tem_pedidos(produto_id):
    return get_connection().execute(
        "SELECT 1 FROM itens_pedido WHERE produto_id = ? LIMIT 1", (produto_id,)
    ).fetchone() is not None


def contar():
    return get_connection().execute("SELECT COUNT(*) FROM pedidos").fetchone()[0]


def resumo_vendas():
    """Contagens e faturamento num único SELECT agregado."""
    row = get_connection().execute(
        "SELECT COUNT(*) AS total_pedidos, SUM(total) AS faturamento,"
        " SUM(CASE WHEN status = ? THEN 1 ELSE 0 END) AS pendentes,"
        " SUM(CASE WHEN status = ? THEN 1 ELSE 0 END) AS aprovados,"
        " SUM(CASE WHEN status = ? THEN 1 ELSE 0 END) AS cancelados"
        " FROM pedidos",
        (STATUS_PENDENTE, STATUS_APROVADO, STATUS_CANCELADO),
    ).fetchone()
    return {
        "total_pedidos": row["total_pedidos"],
        "faturamento": row["faturamento"] or 0,
        "pendentes": row["pendentes"] or 0,
        "aprovados": row["aprovados"] or 0,
        "cancelados": row["cancelados"] or 0,
    }


def apagar_todos():
    with transaction() as conn:
        conn.execute("DELETE FROM itens_pedido")
        conn.execute("DELETE FROM pedidos")
