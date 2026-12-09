"""Conexión SQLite, esquema relacional y datos iniciales."""
import os
import sqlite3
from pathlib import Path

DB_PATH = os.getenv("DB_PATH", str(Path(__file__).resolve().parent.parent / "tienda.db"))

SCHEMA = """
CREATE TABLE IF NOT EXISTS customers (
    id     INTEGER PRIMARY KEY AUTOINCREMENT,
    name   TEXT    NOT NULL,
    email  TEXT    NOT NULL UNIQUE,
    dni    TEXT    NOT NULL UNIQUE,
    active INTEGER NOT NULL DEFAULT 1 CHECK (active IN (0, 1))
);

CREATE TABLE IF NOT EXISTS products (
    id    INTEGER PRIMARY KEY AUTOINCREMENT,
    name  TEXT    NOT NULL,
    price REAL    NOT NULL CHECK (price >= 0),
    stock INTEGER NOT NULL CHECK (stock >= 0)
);

CREATE TABLE IF NOT EXISTS sales (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id INTEGER NOT NULL REFERENCES customers(id),
    created_at  TEXT    NOT NULL DEFAULT (datetime('now', 'localtime')),
    total       REAL    NOT NULL CHECK (total >= 0)
);

CREATE TABLE IF NOT EXISTS sale_details (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    sale_id    INTEGER NOT NULL REFERENCES sales(id) ON DELETE CASCADE,
    product_id INTEGER NOT NULL REFERENCES products(id),
    quantity   INTEGER NOT NULL CHECK (quantity > 0),
    unit_price REAL    NOT NULL,
    subtotal   REAL    NOT NULL
);
"""


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row            # filas accesibles como diccionarios
    conn.execute("PRAGMA foreign_keys = ON;")  # integridad referencial obligatoria
    return conn


def get_db():
    """Dependencia de FastAPI: una conexión por request."""
    conn = get_connection()
    try:
        yield conn
    finally:
        conn.close()


def init_db() -> None:
    conn = get_connection()
    try:
        conn.executescript(SCHEMA)
        if conn.execute("SELECT COUNT(*) FROM customers").fetchone()[0] == 0:
            conn.executemany(
                "INSERT INTO customers (name, email, dni, active) VALUES (?, ?, ?, ?)",
                [
                    ("juan perez", "juan@mail.com", "30111222", 1),
                    ("ana gomez", "ana@mail.com", "28999888", 1),
                    ("melina figueroa", "meli@meli.com", "543354124", 1),
                    ("carlos inactivo", "carlos@mail.com", "20555444", 0),
                ],
            )
        if conn.execute("SELECT COUNT(*) FROM products").fetchone()[0] == 0:
            conn.executemany(
                "INSERT INTO products (name, price, stock) VALUES (?, ?, ?)",
                [
                    ("silla", 15000.00, 100),
                    ("mesa", 35000.00, 49),
                    ("armario", 100000.00, 30),
                    ("mesa de noche", 5000.00, 25),
                    ("sillon", 80000.00, 0),
                ],
            )
        conn.commit()
    finally:
        conn.close()
