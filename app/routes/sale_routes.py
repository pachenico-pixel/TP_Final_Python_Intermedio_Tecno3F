import sqlite3

from fastapi import APIRouter, Depends, status

from app.controllers import sale_controller as ctrl
from app.database import get_db
from app.views.schemas import SaleCreate, SaleOut

router = APIRouter(prefix="/sales", tags=["Ventas"])


@router.get("", response_model=list[SaleOut])
def list_sales(conn: sqlite3.Connection = Depends(get_db)):
    return ctrl.list_sales(conn)


@router.get("/{sale_id}", response_model=SaleOut)
def get_sale(sale_id: int, conn: sqlite3.Connection = Depends(get_db)):
    return ctrl.get_sale(conn, sale_id)


@router.post("", response_model=SaleOut, status_code=status.HTTP_201_CREATED)
def create_sale(data: SaleCreate, conn: sqlite3.Connection = Depends(get_db)):
    return ctrl.create_sale(conn, data)
