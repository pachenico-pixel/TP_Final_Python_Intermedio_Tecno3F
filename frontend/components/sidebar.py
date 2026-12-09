import customtkinter as ctk


class Sidebar(ctk.CTkFrame):
    """Barra lateral fija de navegación."""

    def __init__(self, master, items: list[tuple[str, str]], on_select):
        super().__init__(master, width=200, corner_radius=0)
        self.pack_propagate(False)
        self._buttons: dict[str, ctk.CTkButton] = {}
        ctk.CTkLabel(self, text="🛋  Mueblería", font=ctk.CTkFont(size=20, weight="bold")).pack(pady=(24, 24))
        for key, label in items:
            btn = ctk.CTkButton(self, text=label, anchor="w", height=40, fg_color="transparent",
                                text_color=("black", "white"), hover_color=("gray75", "gray30"),
                                command=lambda k=key: on_select(k))
            btn.pack(fill="x", padx=12, pady=3)
            self._buttons[key] = btn

    def set_active(self, key: str):
        for k, btn in self._buttons.items():
            btn.configure(fg_color=("#3b82f6", "#1d4ed8") if k == key else "transparent")
