from frontend.services.api_client import ApiError, request


def _search(params: dict):
    try:
        return request("GET", "/customers/search", params=params)
    except ApiError as e:
        if e.status == 404:
            return None
        raise


def search_by_email(email: str):
    return _search({"email": email})


def search_by_dni(dni: str):
    return _search({"dni": dni})


def get_customer(customer_id: int):
    return request("GET", f"/customers/{customer_id}")


def list_customers():
    return request("GET", "/customers")


def create_customer(name: str, email: str, dni: str):
    return request("POST", "/customers", json={"name": name, "email": email, "dni": dni})
