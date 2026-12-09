"""Schemas de validación Pydantic (capa 'views' del backend)."""
from pydantic import BaseModel, Field

EMAIL_PATTERN = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"


class CustomerCreate(BaseModel):
    name: str = Field(min_length=2, max_length=80)
    email: str = Field(pattern=EMAIL_PATTERN)
    dni: str = Field(min_length=6, max_length=15, pattern=r"^\d+$")


class CustomerOut(BaseModel):
    id: int
    name: str
    email: str
    dni: str
    active: bool


class ProductCreate(BaseModel):
    name: str = Field(min_length=2, max_length=80)
    price: float = Field(ge=0)
    stock: int = Field(ge=0)


class ProductOut(BaseModel):
    id: int
    name: str
    price: float
    stock: int


class SaleItemIn(BaseModel):
    product_id: int
    quantity: int = Field(gt=0)


class SaleCreate(BaseModel):
    customer_id: int
    items: list[SaleItemIn] = Field(min_length=1)


class SaleDetailOut(BaseModel):
    product_id: int
    product_name: str
    quantity: int
    unit_price: float
    subtotal: float


class SaleOut(BaseModel):
    id: int
    customer_id: int
    customer_name: str
    created_at: str
    total: float
    details: list[SaleDetailOut]
