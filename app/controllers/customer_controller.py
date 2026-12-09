import sqlite3

from fastapi import HTTPException, status

from app.models import customer_model
from app.views.schemas import CustomerCreate


def _out(c: dict) -> dict:
    return {**c, "active": bool(c["active"])}


def list_customers(conn):
    return [_out(c) for c in customer_model.get_all(conn)]


def get_customer(conn, customer_id: int):
    c = customer_model.get_by_id(conn, customer_id)
    if not c:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Cliente no encontrado")
    return _out(c)


def search_customer(conn, email: str | None, dni: str | None):
    """Búsqueda exacta por identificador unívoco (email o DNI)."""
    if email:
        c = customer_model.get_by_email(conn, email.strip())
    elif dni:
        c = customer_model.get_by_dni(conn, dni.strip())
    else:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Indicá 'email' o 'dni' para buscar")
    if not c:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "No existe un cliente con ese dato")
    return _out(c)


def create_customer(conn, data: CustomerCreate):
    try:
        new_id = customer_model.insert(conn, data.name.strip().lower(), data.email, data.dni)
        conn.commit()
    except sqlite3.IntegrityError:
        conn.rollback()
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Ya existe un cliente con ese email o DNI")
    return _out(customer_model.get_by_id(conn, new_id))
