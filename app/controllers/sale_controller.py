"""Operación transaccional principal: registrar una venta (ACID)."""
from fastapi import HTTPException, status

from app.models import customer_model, product_model, sale_model
from app.views.schemas import SaleCreate


def _build(conn, sale_id: int) -> dict:
    header = sale_model.get_header(conn, sale_id)
    return {**header, "details": sale_model.get_details(conn, sale_id)}


def create_sale(conn, data: SaleCreate) -> dict:
    # Regla de negocio: unificar renglones repetidos del mismo producto
    merged: dict[int, int] = {}
    for item in data.items:
        merged[item.product_id] = merged.get(item.product_id, 0) + item.quantity

    try:
        conn.execute("BEGIN IMMEDIATE")  # bloquea escritores concurrentes: valida y descuenta sin carreras

        customer = customer_model.get_by_id(conn, data.customer_id)
        if not customer:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "Cliente no encontrado")
        if not customer["active"]:
            raise HTTPException(status.HTTP_400_BAD_REQUEST, "El cliente está inactivo y no puede comprar")

        lines, total = [], 0.0
        for product_id, qty in merged.items():
            product = product_model.get_by_id(conn, product_id)
            if not product:
                raise HTTPException(status.HTTP_404_NOT_FOUND, f"Producto #{product_id} no encontrado")
            if product["stock"] < qty:
                raise HTTPException(
                    status.HTTP_400_BAD_REQUEST,
                    f"Stock insuficiente para '{product['name']}': disponible {product['stock']}, pedido {qty}",
                )
            if not product_model.decrease_stock(conn, product_id, qty):
                raise HTTPException(status.HTTP_400_BAD_REQUEST,
                                    f"No se pudo reservar stock de '{product['name']}'")
            subtotal = round(product["price"] * qty, 2)
            total += subtotal
            lines.append((product_id, qty, product["price"], subtotal))

        sale_id = sale_model.insert_sale(conn, data.customer_id, round(total, 2))
        for product_id, qty, unit_price, subtotal in lines:
            sale_model.insert_detail(conn, sale_id, product_id, qty, unit_price, subtotal)

        conn.commit()
    except Exception:
        conn.rollback()  # cualquier fallo deshace cabecera, detalle y stock
        raise
    return _build(conn, sale_id)


def get_sale(conn, sale_id: int) -> dict:
    if not sale_model.get_header(conn, sale_id):
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Venta no encontrada")
    return _build(conn, sale_id)


def list_sales(conn) -> list[dict]:
    return [_build(conn, sid) for sid in sale_model.get_all_ids(conn)]
