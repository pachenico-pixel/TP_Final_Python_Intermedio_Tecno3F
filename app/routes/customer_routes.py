import sqlite3

from fastapi import APIRouter, Depends, status

from app.controllers import customer_controller as ctrl
from app.database import get_db
from app.views.schemas import CustomerCreate, CustomerOut

router = APIRouter(prefix="/customers", tags=["Clientes"])


@router.get("", response_model=list[CustomerOut])
def list_customers(conn: sqlite3.Connection = Depends(get_db)):
    return ctrl.list_customers(conn)


# IMPORTANTE: /search antes de /{customer_id}
@router.get("/search", response_model=CustomerOut)
def search_customer(email: str | None = None, dni: str | None = None,
                    conn: sqlite3.Connection = Depends(get_db)):
    return ctrl.search_customer(conn, email, dni)


@router.get("/{customer_id}", response_model=CustomerOut)
def get_customer(customer_id: int, conn: sqlite3.Connection = Depends(get_db)):
    return ctrl.get_customer(conn, customer_id)


@router.post("", response_model=CustomerOut, status_code=status.HTTP_201_CREATED)
def create_customer(data: CustomerCreate, conn: sqlite3.Connection = Depends(get_db)):
    return ctrl.create_customer(conn, data)
