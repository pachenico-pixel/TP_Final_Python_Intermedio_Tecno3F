"""Cliente HTTP base: centraliza requests y manejo de errores."""
import requests

from frontend import config


class ApiError(Exception):
    def __init__(self, status: int, detail: str):
        super().__init__(detail)
        self.status = status
        self.detail = detail


def _extract_detail(resp: requests.Response) -> str:
    try:
        detail = resp.json().get("detail", resp.text)
    except ValueError:
        return resp.text or f"Error HTTP {resp.status_code}"
    if isinstance(detail, list):  # errores 422 de validación
        return "; ".join(f"{'.'.join(map(str, d.get('loc', [])[1:]))}: {d.get('msg')}" for d in detail)
    return str(detail)


def request(method: str, path: str, **kwargs):
    try:
        resp = requests.request(method, config.API_URL + path,
                                timeout=config.REQUEST_TIMEOUT, **kwargs)
    except requests.ConnectionError:
        raise ApiError(0, "No se pudo conectar con el servidor. ¿Está corriendo main.py?")
    except requests.Timeout:
        raise ApiError(0, "El servidor tardó demasiado en responder")
    if resp.status_code >= 400:
        raise ApiError(resp.status_code, _extract_detail(resp))
    return resp.json()
