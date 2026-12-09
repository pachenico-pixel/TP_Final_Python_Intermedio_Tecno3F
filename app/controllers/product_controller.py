from fastapi import HTTPException, status

from app.models import product_model
from app.views.schemas import ProductCreate


def list_products(conn):
    return product_model.get_all(conn)


def get_product(conn, product_id: int):
    p = product_model.get_by_id(conn, product_id)
    if not p:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Producto no encontrado")
    return p


def search_products(conn, name: str):
    name = name.strip()
    if not name:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "El nombre a buscar no puede estar vacío")
    results = product_model.search_by_name(conn, name)
    if not results:
        raise HTTPException(status.HTTP_404_NOT_FOUND, f"No se encontraron productos para '{name}'")
    return results


def create_product(conn, data: ProductCreate):
    try:
        new_id = product_model.insert(conn, data.name.strip().lower(), data.price, data.stock)
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    return product_model.get_by_id(conn, new_id)
