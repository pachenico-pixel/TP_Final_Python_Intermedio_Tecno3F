import customtkinter as ctk

from frontend import config
from frontend.components.cards import DataTable
from frontend.components.forms import RecordForm
from frontend.services import product_service
from frontend.services.api_client import ApiError


class ProductsView(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color="transparent")
        ctk.CTkLabel(self, text="Productos", font=ctk.CTkFont(size=26, weight="bold")).pack(pady=(14, 10))
        self.form = RecordForm(self, "Nuevo producto",
                               [("name", "Nombre"), ("price", "Precio"), ("stock", "Stock")], self._create)
        self.form.pack(fill="x", padx=24, pady=(0, 10))
        self.table = DataTable(self, ["ID", "Nombre", "Precio", "Stock"])
        self.table.pack(fill="both", expand=True, padx=24, pady=(0, 16))

    def _create(self, v: dict):
        try:
            price, stock = float(v["price"].replace(",", ".")), int(v["stock"])
        except ValueError:
            self.form.status.show("⚠ Precio debe ser numérico y stock entero", "warning")
            return
        try:
            p = product_service.create_product(v["name"], price, stock)
        except ApiError as e:
            self.form.status.show(f"✗ {e.detail}", "error")
            return
        self.form.status.show(f"✓ Producto #{p['id']} {p['name']} creado", "success")
        self.form.clear()
        self.refresh()

    def refresh(self):
        try:
            rows = [(p["id"], p["name"], config.money(p["price"]), p["stock"])
                    for p in product_service.list_products()]
            self.table.set_rows(rows)
        except ApiError as e:
            self.form.status.show(f"✗ {e.detail}", "error")
