from frontend.services.api_client import ApiError, request


def search(name: str) -> list[dict]:
    """Búsqueda parcial. Devuelve [] si no hay coincidencias."""
    try:
        return request("GET", "/products/search", params={"name": name})
    except ApiError as e:
        if e.status == 404:
            return []
        raise


def get_product(product_id: int):
    return request("GET", f"/products/{product_id}")


def list_products():
    return request("GET", "/products")


def create_product(name: str, price: float, stock: int):
    return request("POST", "/products", json={"name": name, "price": price, "stock": stock})
