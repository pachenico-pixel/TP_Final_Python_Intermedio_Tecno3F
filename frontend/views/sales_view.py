"""Nueva Venta: implementa la Pauta Desafío (Requerimientos A y B)."""
import customtkinter as ctk

from frontend import config
from frontend.components.cards import CartList, ProductResultList, StatusLabel
from frontend.components.forms import SearchBar
from frontend.services import customer_service, product_service, sale_service
from frontend.services.api_client import ApiError


class SalesView(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color="transparent")
        self.customer: dict | None = None
        self.product: dict | None = None
        self.cart: dict[int, dict] = {}

        ctk.CTkLabel(self, text="Nueva Venta", font=ctk.CTkFont(size=26, weight="bold")).pack(pady=(14, 10))

        # ---- Requerimiento A: cliente por identificador unívoco ----
        ctk.CTkLabel(self, text="1. Cliente (email o DNI)", anchor="w",
                     font=ctk.CTkFont(weight="bold")).pack(fill="x", padx=24)
        self.customer_search = SearchBar(self, "ej: meli@meli.com o 543354124", self._search_customer)
        self.customer_search.pack(fill="x", padx=24, pady=(4, 2))
        self.customer_status = StatusLabel(self)
        self.customer_status.pack(fill="x", padx=28, pady=(0, 8))

        # ---- Requerimiento B: producto por coincidencia parcial ----
        ctk.CTkLabel(self, text="2. Producto (nombre)", anchor="w",
                     font=ctk.CTkFont(weight="bold")).pack(fill="x", padx=24)
        self.product_search = SearchBar(self, "ej: mesa, armario...", self._search_product)
        self.product_search.pack(fill="x", padx=24, pady=(4, 2))
        self.results = ProductResultList(self)
        self.results.pack(fill="x", padx=24)
        self.product_status = StatusLabel(self)
        self.product_status.pack(fill="x", padx=28, pady=(0, 4))

        qty_row = ctk.CTkFrame(self, fg_color="transparent")
        qty_row.pack(fill="x", padx=24, pady=(0, 8))
        ctk.CTkLabel(qty_row, text="Cantidad:").pack(side="left", padx=(4, 6))
        self.qty_entry = ctk.CTkEntry(qty_row, width=80, state="disabled")
        self.qty_entry.pack(side="left")
        self.qty_entry.bind("<Return>", lambda _e: self._add_to_cart())
        self.add_btn = ctk.CTkButton(qty_row, text="Agregar al carrito", state="disabled",
                                     command=self._add_to_cart)
        self.add_btn.pack(side="left", padx=10)

        # ---- Carrito ----
        ctk.CTkLabel(self, text="3. Carrito", anchor="w",
                     font=ctk.CTkFont(weight="bold")).pack(fill="x", padx=24)
        self.cart_list = CartList(self, on_remove=self._remove_from_cart)
        self.cart_list.pack(fill="x", padx=24, pady=4)
        footer = ctk.CTkFrame(self, fg_color="transparent")
        footer.pack(fill="x", padx=24, pady=4)
        self.total_label = ctk.CTkLabel(footer, text="Total: $0.00", font=ctk.CTkFont(size=18, weight="bold"))
        self.total_label.pack(side="left")
        self.confirm_btn = ctk.CTkButton(footer, text="Confirmar venta", fg_color="#16a34a",
                                         hover_color="#15803d", state="disabled", command=self._confirm)
        self.confirm_btn.pack(side="right")
        ctk.CTkButton(footer, text="Vaciar", fg_color="gray40", width=80,
                      command=self._clear_cart).pack(side="right", padx=8)
        self.sale_status = StatusLabel(self)
        self.sale_status.pack(fill="x", padx=28, pady=4)
        self._render_cart()

    # ---------------- Requerimiento A ----------------
    def _search_customer(self, text: str):
        if not text:
            self.customer_status.show("Ingresá un email o DNI para buscar", "warning")
            return
        try:
            c = (customer_service.search_by_email(text) if "@" in text
                 else customer_service.search_by_dni(text))
        except ApiError as e:
            self.customer = None
            self.customer_status.show(f"✗ {e.detail}", "error")
            self._update_confirm_state()
            return
        if c is None:
            self.customer = None
            self.customer_status.show("✗ No existe un cliente con ese dato", "error")
        elif not c["active"]:
            self.customer = None
            self.customer_status.show(f"⚠ Cliente #{c['id']} {c['name']} está INACTIVO y no puede comprar", "warning")
        else:
            self.customer = c
            self.customer_status.show(f"✓ Cliente: #{c['id']} {c['name']} ({c['dni']}) - Activo", "success")
        self._update_confirm_state()

    # ---------------- Requerimiento B ----------------
    def _search_product(self, text: str):
        self.results.clear()
        self._reset_selection(keep_status=True)
        if not text:
            self.product_status.show("Ingresá un nombre para buscar", "warning")
            return
        try:
            products = product_service.search(text)
        except ApiError as e:
            self.product_status.show(f"✗ {e.detail}", "error")
            return
        if not products:
            self.product_status.show(f"✗ No se encontraron productos para '{text}'", "error")
        elif len(products) == 1:
            self._select_product(products[0])
        else:
            self.results.set_products(products, self._select_product)
            self.product_status.show(f"Se encontraron {len(products)} productos. Elegí uno:", "info")

    def _select_product(self, product: dict):
        try:  # stock en tiempo real
            product = product_service.get_product(product["id"])
        except ApiError as e:
            self.product_status.show(f"✗ {e.detail}", "error")
            return
        self.product = product
        self.results.clear()
        text = f"✓ Seleccionado: #{product['id']} {product['name']} | {config.money(product['price'])} (Stock: {product['stock']})"
        if product["stock"] <= 0:
            self.product_status.show(text + " - SIN STOCK", "warning")
            return
        self.product_status.show(text, "success")
        self.qty_entry.configure(state="normal")
        self.qty_entry.delete(0, "end")
        self.qty_entry.insert(0, "1")
        self.add_btn.configure(state="normal")
        self.qty_entry.focus()

    def _reset_selection(self, keep_status: bool = False):
        self.product = None
        self.qty_entry.configure(state="normal")
        self.qty_entry.delete(0, "end")
        self.qty_entry.configure(state="disabled")
        self.add_btn.configure(state="disabled")
        if not keep_status:
            self.product_status.clear()

    # ---------------- Carrito ----------------
    def _add_to_cart(self):
        if not self.product:
            return
        try:
            qty = int(self.qty_entry.get())
            if qty <= 0:
                raise ValueError
        except ValueError:
            self.product_status.show("⚠ La cantidad debe ser un entero mayor a 0", "warning")
            return
        p = self.product
        in_cart = self.cart.get(p["id"], {}).get("quantity", 0)
        if in_cart + qty > p["stock"]:
            self.product_status.show(
                f"⚠ Stock insuficiente: disponible {p['stock']}, ya en carrito {in_cart}", "warning")
            return
        self.cart[p["id"]] = {"id": p["id"], "name": p["name"], "price": p["price"],
                              "quantity": in_cart + qty}
        self._render_cart()
        self._reset_selection()
        self.product_search.clear()
        self.sale_status.clear()

    def _remove_from_cart(self, product_id: int):
        self.cart.pop(product_id, None)
        self._render_cart()

    def _clear_cart(self):
        self.cart.clear()
        self._render_cart()

    def _render_cart(self):
        items = list(self.cart.values())
        self.cart_list.set_items(items)
        total = sum(i["price"] * i["quantity"] for i in items)
        self.total_label.configure(text=f"Total: {config.money(total)}")
        self._update_confirm_state()

    def _update_confirm_state(self):
        ok = self.customer is not None and bool(self.cart)
        self.confirm_btn.configure(state="normal" if ok else "disabled")

    def _confirm(self):
        if not (self.customer and self.cart):
            return
        items = [{"product_id": i["id"], "quantity": i["quantity"]} for i in self.cart.values()]
        try:
            sale = sale_service.create_sale(self.customer["id"], items)
        except ApiError as e:
            self.sale_status.show(f"✗ No se pudo registrar la venta: {e.detail}", "error")
            return
        self.sale_status.show(
            f"✓ Venta #{sale['id']} registrada para {sale['customer_name']} - Total {config.money(sale['total'])}",
            "success")
        self.cart.clear()
        self._render_cart()
        self._reset_selection()
        self.product_search.clear()
        self.customer = None
        self.customer_search.clear()
        self.customer_status.clear()
        self.results.clear()
        self._update_confirm_state()

    # ---------------- Sincronización al cambiar de solapa ----------------
    def refresh(self):
        if self.product:
            try:
                self._select_product(self.product)
            except ApiError:
                pass
        if self.customer:
            try:
                c = customer_service.get_customer(self.customer["id"])
                self.customer = c if c["active"] else None
                if not self.customer:
                    self.customer_status.show("⚠ El cliente fue desactivado", "warning")
                self._update_confirm_state()
            except ApiError as e:
                self.customer_status.show(f"✗ {e.detail}", "error")
