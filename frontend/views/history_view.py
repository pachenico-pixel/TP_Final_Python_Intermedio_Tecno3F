import customtkinter as ctk

from frontend import config
from frontend.components.cards import DataTable, StatusLabel
from frontend.services import sale_service
from frontend.services.api_client import ApiError


class HistoryView(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color="transparent")
        ctk.CTkLabel(self, text="Historial de Ventas", font=ctk.CTkFont(size=26, weight="bold")).pack(pady=(14, 10))
        self.status = StatusLabel(self)
        self.status.pack(fill="x", padx=28)
        self.table = DataTable(self, ["Venta", "Fecha", "Cliente", "Detalle", "Total"])
        self.table.pack(fill="both", expand=True, padx=24, pady=(4, 16))

    def refresh(self):
        try:
            sales = sale_service.list_sales()
        except ApiError as e:
            self.status.show(f"✗ {e.detail}", "error")
            return
        self.status.clear()
        rows = []
        for s in sales:
            detail = ", ".join(f"{d['product_name']} x{d['quantity']}" for d in s["details"])
            rows.append((f"#{s['id']}", s["created_at"], s["customer_name"], detail, config.money(s["total"])))
        self.table.set_rows(rows)
