"""Widgets de visualización reutilizables."""
import customtkinter as ctk

from frontend import config


class StatusLabel(ctk.CTkLabel):
    """Etiqueta de estado coloreada (success / error / warning / info)."""

    def __init__(self, master, **kwargs):
        super().__init__(master, text="", anchor="w", justify="left", **kwargs)

    def show(self, text: str, kind: str = "info"):
        self.configure(text=text, text_color=config.COLORS.get(kind, config.COLORS["info"]))

    def clear(self):
        self.configure(text="")


class ProductResultList(ctk.CTkFrame):
    """Listado de productos coincidentes para elegir uno."""

    def __init__(self, master):
        super().__init__(master, fg_color="transparent")

    def clear(self):
        for w in self.winfo_children():
            w.destroy()

    def set_products(self, products: list[dict], on_select):
        self.clear()
        for p in products:
            text = f"#{p['id']} {p['name']} ({config.money(p['price'])}) [Stock: {p['stock']}]"
            ctk.CTkButton(self, text=text, anchor="w", fg_color=("gray85", "gray20"),
                          hover_color=("gray75", "gray30"), text_color=("black", "white"),
                          command=lambda prod=p: on_select(prod)).pack(fill="x", pady=2)


class DataTable(ctk.CTkScrollableFrame):
    """Tabla simple de solo lectura."""

    def __init__(self, master, columns: list[str]):
        super().__init__(master)
        self._columns = columns
        for i in range(len(columns)):
            self.grid_columnconfigure(i, weight=1, uniform="col")
        self.set_rows([])

    def set_rows(self, rows: list[tuple]):
        for w in self.winfo_children():
            w.destroy()
        for c, title in enumerate(self._columns):
            ctk.CTkLabel(self, text=title, font=ctk.CTkFont(weight="bold"), anchor="w").grid(
                row=0, column=c, sticky="w", padx=8, pady=4)
        for r, row in enumerate(rows, start=1):
            for c, value in enumerate(row):
                ctk.CTkLabel(self, text=str(value), anchor="w").grid(
                    row=r, column=c, sticky="w", padx=8, pady=2)


class CartList(ctk.CTkScrollableFrame):
    """Carrito con botón para quitar cada renglón."""

    def __init__(self, master, on_remove):
        super().__init__(master, height=160)
        self._on_remove = on_remove

    def set_items(self, items: list[dict]):
        for w in self.winfo_children():
            w.destroy()
        if not items:
            ctk.CTkLabel(self, text="El carrito está vacío", text_color=config.COLORS["muted"]).pack(pady=8)
        for it in items:
            row = ctk.CTkFrame(self, fg_color="transparent")
            row.pack(fill="x", pady=2)
            sub = it["price"] * it["quantity"]
            ctk.CTkLabel(row, anchor="w",
                         text=f"#{it['id']} {it['name']}  x{it['quantity']}  @ {config.money(it['price'])}  =  {config.money(sub)}"
                         ).pack(side="left", padx=6)
            ctk.CTkButton(row, text="Quitar", width=70, fg_color="#b91c1c", hover_color="#991b1b",
                          command=lambda pid=it["id"]: self._on_remove(pid)).pack(side="right", padx=6)
