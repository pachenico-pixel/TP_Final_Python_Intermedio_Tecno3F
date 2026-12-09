from frontend.services.api_client import request


def create_sale(customer_id: int, items: list[dict]):
    return request("POST", "/sales", json={"customer_id": customer_id, "items": items})


def list_sales():
    return request("GET", "/sales")
