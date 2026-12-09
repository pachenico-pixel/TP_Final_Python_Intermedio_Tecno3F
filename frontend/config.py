"""Configuración central del frontend."""
import os

API_URL = os.getenv("API_URL", "http://127.0.0.1:8000")
REQUEST_TIMEOUT = 5  # segundos

APP_TITLE = "Mueblería - Gestión de Ventas"
WINDOW_SIZE = "1100x720"
APPEARANCE = "dark"

COLORS = {
    "success": "#22c55e",
    "error": "#ef4444",
    "warning": "#f59e0b",
    "info": "#3b82f6",
    "muted": "#9ca3af",
}


def money(value: float) -> str:
    return f"${value:.2f}"
