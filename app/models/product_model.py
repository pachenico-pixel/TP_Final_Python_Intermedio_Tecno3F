"""Acceso a datos de productos."""
import sqlite3


def _escape_like(text: str) -> str:
    return text.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


def get_all(conn: sqlite3.Connection) -> list[dict]:
    return [dict(r) for r in conn.execute("SELECT * FROM products ORDER BY id")]


def get_by_id(conn, product_id: int):
    row = conn.execute("SELECT * FROM products WHERE id = ?", (product_id,)).fetchone()
    return dict(row) if row else None


def search_by_name(conn, name: str) -> list[dict]:
    """Coincidencia parcial: LIKE %nombre%."""
    rows = conn.execute(
        "SELECT * FROM products WHERE name LIKE ? ESCAPE '\\' ORDER BY name",
        (f"%{_escape_like(name)}%",),
    ).fetchall()
    return [dict(r) for r in rows]


def insert(conn, name: str, price: float, stock: int) -> int:
    cur = conn.execute(
        "INSERT INTO products (name, price, stock) VALUES (?, ?, ?)", (name, price, stock))
    return cur.lastrowid


def decrease_stock(conn, product_id: int, quantity: int) -> bool:
    """Resta atómica: solo si hay stock suficiente. Devuelve True si actualizó."""
    cur = conn.execute(
        "UPDATE products SET stock = stock - ? WHERE id = ? AND stock >= ?",
        (quantity, product_id, quantity),
    )
    return cur.rowcount == 1
