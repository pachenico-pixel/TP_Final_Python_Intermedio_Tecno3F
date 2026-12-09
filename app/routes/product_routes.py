import sqlite3

from fastapi import APIRouter, Depends, status

from app.controllers import product_controller as ctrl
from app.database import get_db
from app.views.schemas import ProductCreate, ProductOut

router = APIRouter(prefix="/products", tags=["Productos"])


@router.get("", response_model=list[ProductOut])
def list_products(conn: sqlite3.Connection = Depends(get_db)):
    return ctrl.list_products(conn)


@router.get("/search", response_model=list[ProductOut])
def search_products(name: str = "", conn: sqlite3.Connection = Depends(get_db)):
    return ctrl.search_products(conn, name)


@router.get("/{product_id}", response_model=ProductOut)
def get_product(product_id: int, conn: sqlite3.Connection = Depends(get_db)):
    return ctrl.get_product(conn, product_id)


@router.post("", response_model=ProductOut, status_code=status.HTTP_201_CREATED)
def create_product(data: ProductCreate, conn: sqlite3.Connection = Depends(get_db)):
    return ctrl.create_product(conn, data)
