"""MainWindow: ventana principal y orquestador de vistas."""
import customtkinter as ctk

from frontend import config
from frontend.components.sidebar import Sidebar
from frontend.views.customers_view import CustomersView
from frontend.views.history_view import HistoryView
from frontend.views.products_view import ProductsView
from frontend.views.sales_view import SalesView


class MainWindow(ctk.CTk):
    def __init__(self):
        super().__init__()
        ctk.set_appearance_mode(config.APPEARANCE)
        self.title(config.APP_TITLE)
        self.geometry(config.WINDOW_SIZE)
        self.minsize(900, 650)

        self.sidebar = Sidebar(self, [("sales", "🛒  Nueva Venta"), ("customers", "👤  Clientes"),
                                      ("products", "📦  Productos"), ("history", "🧾  Historial")],
                               on_select=self.show_view)
        self.sidebar.pack(side="left", fill="y")

        self.container = ctk.CTkFrame(self, fg_color="transparent")
        self.container.pack(side="right", fill="both", expand=True)

        self.views = {
            "sales": SalesView(self.container),
            "customers": CustomersView(self.container),
            "products": ProductsView(self.container),
            "history": HistoryView(self.container),
        }
        self.current = None
        self.show_view("sales")

    def show_view(self, key: str):
        if self.current is not None:
            self.current.pack_forget()
        self.current = self.views[key]
        self.current.pack(fill="both", expand=True)
        self.sidebar.set_active(key)
        self.current.refresh()  # sincroniza datos al cambiar de solapa
