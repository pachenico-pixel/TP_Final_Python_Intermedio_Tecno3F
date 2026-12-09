"""Acceso a datos de clientes. Todas las consultas usan parámetros (?)."""
import sqlite3


def _one(row):
    return dict(row) if row else None


def get_all(conn: sqlite3.Connection) -> list[dict]:
    return [dict(r) for r in conn.execute("SELECT * FROM customers ORDER BY id")]


def get_by_id(conn, customer_id: int):
    return _one(conn.execute("SELECT * FROM customers WHERE id = ?", (customer_id,)).fetchone())


def get_by_email(conn, email: str):
    return _one(conn.execute(
        "SELECT * FROM customers WHERE LOWER(email) = LOWER(?)", (email,)).fetchone())


def get_by_dni(conn, dni: str):
    return _one(conn.execute("SELECT * FROM customers WHERE dni = ?", (dni,)).fetchone())


def insert(conn, name: str, email: str, dni: str) -> int:
    cur = conn.execute(
        "INSERT INTO customers (name, email, dni, active) VALUES (?, ?, ?, 1)",
        (name, email.lower(), dni),
    )
    return cur.lastrowid
