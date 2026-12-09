import customtkinter as ctk

from frontend.components.cards import DataTable
from frontend.components.forms import RecordForm
from frontend.services import customer_service
from frontend.services.api_client import ApiError


class CustomersView(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color="transparent")
        ctk.CTkLabel(self, text="Clientes", font=ctk.CTkFont(size=26, weight="bold")).pack(pady=(14, 10))
        self.form = RecordForm(self, "Nuevo cliente",
                               [("name", "Nombre"), ("email", "Email"), ("dni", "DNI")], self._create)
        self.form.pack(fill="x", padx=24, pady=(0, 10))
        self.table = DataTable(self, ["ID", "Nombre", "Email", "DNI", "Estado"])
        self.table.pack(fill="both", expand=True, padx=24, pady=(0, 16))

    def _create(self, v: dict):
        if not all(v.values()):
            self.form.status.show("⚠ Completá todos los campos", "warning")
            return
        try:
            c = customer_service.create_customer(v["name"], v["email"], v["dni"])
        except ApiError as e:
            self.form.status.show(f"✗ {e.detail}", "error")
            return
        self.form.status.show(f"✓ Cliente #{c['id']} {c['name']} creado", "success")
        self.form.clear()
        self.refresh()

    def refresh(self):
        try:
            rows = [(c["id"], c["name"], c["email"], c["dni"], "Activo" if c["active"] else "Inactivo")
                    for c in customer_service.list_customers()]
            self.table.set_rows(rows)
        except ApiError as e:
            self.form.status.show(f"✗ {e.detail}", "error")
