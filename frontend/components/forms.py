"""Widgets de formulario reutilizables."""
import customtkinter as ctk

from frontend.components.cards import StatusLabel


class SearchBar(ctk.CTkFrame):
    """Entry + botón 'Buscar'. También dispara con la tecla Enter."""

    def __init__(self, master, placeholder: str, on_search):
        super().__init__(master, fg_color="transparent")
        self._on_search = on_search
        self.entry = ctk.CTkEntry(self, placeholder_text=placeholder, height=36)
        self.entry.pack(side="left", fill="x", expand=True, padx=(0, 8))
        self.button = ctk.CTkButton(self, text="Buscar", width=100, height=36, command=self._trigger)
        self.button.pack(side="right")
        self.entry.bind("<Return>", lambda _e: self._trigger())

    def _trigger(self):
        self._on_search(self.entry.get().strip())

    def clear(self):
        self.entry.delete(0, "end")


class RecordForm(ctk.CTkFrame):
    """Formulario genérico de alta: campos + botón + estado."""

    def __init__(self, master, title: str, fields: list[tuple[str, str]], on_submit):
        super().__init__(master)
        self._on_submit = on_submit
        self._entries: dict[str, ctk.CTkEntry] = {}
        ctk.CTkLabel(self, text=title, font=ctk.CTkFont(size=16, weight="bold")).grid(
            row=0, column=0, columnspan=len(fields) + 1, sticky="w", padx=12, pady=(10, 4))
        for col, (key, label) in enumerate(fields):
            ctk.CTkLabel(self, text=label, anchor="w").grid(row=1, column=col, sticky="w", padx=12)
            entry = ctk.CTkEntry(self, width=180)
            entry.grid(row=2, column=col, padx=12, pady=(0, 8))
            entry.bind("<Return>", lambda _e: self._submit())
            self._entries[key] = entry
        ctk.CTkButton(self, text="Guardar", command=self._submit, width=100).grid(
            row=2, column=len(fields), padx=12, pady=(0, 8))
        self.status = StatusLabel(self)
        self.status.grid(row=3, column=0, columnspan=len(fields) + 1, sticky="w", padx=12, pady=(0, 8))

    def _submit(self):
        self._on_submit({k: e.get().strip() for k, e in self._entries.items()})

    def clear(self):
        for e in self._entries.values():
            e.delete(0, "end")
