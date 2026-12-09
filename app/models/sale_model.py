"""Acceso a datos de ventas (cabecera y detalle)."""


def insert_sale(conn, customer_id: int, total: float) -> int:
    cur = conn.execute(
        "INSERT INTO sales (customer_id, total) VALUES (?, ?)", (customer_id, total))
    return cur.lastrowid


def insert_detail(conn, sale_id: int, product_id: int, quantity: int,
                  unit_price: float, subtotal: float) -> int:
    cur = conn.execute(
        "INSERT INTO sale_details (sale_id, product_id, quantity, unit_price, subtotal) "
        "VALUES (?, ?, ?, ?, ?)",
        (sale_id, product_id, quantity, unit_price, subtotal),
    )
    return cur.lastrowid


def get_header(conn, sale_id: int):
    row = conn.execute(
        "SELECT s.id, s.customer_id, c.name AS customer_name, s.created_at, s.total "
        "FROM sales s JOIN customers c ON c.id = s.customer_id WHERE s.id = ?",
        (sale_id,),
    ).fetchone()
    return dict(row) if row else None


def get_details(conn, sale_id: int) -> list[dict]:
    rows = conn.execute(
        "SELECT d.product_id, p.name AS product_name, d.quantity, d.unit_price, d.subtotal "
        "FROM sale_details d JOIN products p ON p.id = d.product_id "
        "WHERE d.sale_id = ? ORDER BY d.id",
        (sale_id,),
    ).fetchall()
    return [dict(r) for r in rows]


def get_all_ids(conn) -> list[int]:
    return [r["id"] for r in conn.execute("SELECT id FROM sales ORDER BY id DESC")]
