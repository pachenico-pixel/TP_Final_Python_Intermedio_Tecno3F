"""Servidor FastAPI (se levanta con Uvicorn)."""
from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI

from app.database import init_db
from app.routes import customer_routes, product_routes, sale_routes


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    yield


app = FastAPI(title="Mueblería - API de Ventas", version="1.0.0", lifespan=lifespan)
app.include_router(customer_routes.router)
app.include_router(product_routes.router)
app.include_router(sale_routes.router)


@app.get("/", tags=["Estado"])
def root():
    return {"status": "ok", "docs": "/docs"}


if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
