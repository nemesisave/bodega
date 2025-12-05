import tkinter as tk
from tkinter import ttk
from typing import Optional, Dict, Any, List
from core.logger import logger
from core.utils import utils
from app.app_context import app_context
try:
    from ui.styles.theme import PALETTE
except Exception:
    PALETTE = {"bg": "#f5f7f9", "panel": "#ffffff", "muted": "#9aa3ab"}

class BaseView(ttk.Frame):
    def __init__(self, parent: tk.Widget, controller: Optional['BaseController'] = None):
        super().__init__(parent)
        self.parent: tk.Widget = parent
        self.controller = controller
        self.widgets: Dict[str, tk.Widget] = {}

        self.configure(style="Main.TFrame")
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        self._create_style()
        self._setup_view()
    
    def _create_style(self) -> None:
        style = ttk.Style()
        try:
            if not style.lookup('Main.TFrame', 'background'):
                style.configure('Main.TFrame', background=PALETTE.get('bg', '#f5f7f9'))

            if not style.lookup('Title.TLabel', 'font'):
                style.configure('Title.TLabel', font=("Segoe UI", 16, "bold"), background=PALETTE.get('bg', '#f5f7f9'))

            if not style.lookup('Subtitle.TLabel', 'font'):
                style.configure('Subtitle.TLabel', font=("Segoe UI", 12, "bold"), background=PALETTE.get('bg', '#f5f7f9'))

            if not style.lookup('Normal.TLabel', 'font'):
                style.configure('Normal.TLabel', font=("Segoe UI", 10), background=PALETTE.get('bg', '#f5f7f9'))

            # Buttons: keep only font fallback
            if not style.lookup('Primary.TButton', 'font'):
                style.configure('Primary.TButton', font=("Segoe UI", 10, "bold"))
            if not style.lookup('Secondary.TButton', 'font'):
                style.configure('Secondary.TButton', font=("Segoe UI", 10))

            if not style.lookup('Input.TEntry', 'font'):
                style.configure('Input.TEntry', font=("Segoe UI", 10))

            if not style.lookup('Custom.TCombobox', 'font'):
                style.configure('Custom.TCombobox', font=("Segoe UI", 10))
        except Exception:
            pass
    
    def _setup_view(self) -> None:
        pass

    def _grid_opts(self, kwargs: Dict[str, Any]) -> Dict[str, Any]:
        opts: Dict[str, Any] = {}
        for opt in ("columnspan", "sticky", "pady", "padx"):
            if opt in kwargs:
                opts[opt] = kwargs.pop(opt)
        return opts
    
    def create_title(self, text: str, row: int, column: int = 0, **kwargs) -> ttk.Label:
        grid_opts = self._grid_opts(kwargs)
        label = ttk.Label(self, text=text, style="Title.TLabel", **kwargs)
        label.grid(row=row, column=column, sticky=grid_opts.get("sticky", "w"),
                   pady=grid_opts.get("pady", (10, 20)), padx=grid_opts.get("padx", 10),
                   columnspan=grid_opts.get("columnspan", 1))
        return label
    
    def create_subtitle(self, text: str, row: int, column: int = 0, **kwargs) -> ttk.Label:
        grid_opts = self._grid_opts(kwargs)
        label = ttk.Label(self, text=text, style="Subtitle.TLabel", **kwargs)
        label.grid(row=row, column=column, sticky=grid_opts.get("sticky", "w"),
                   pady=grid_opts.get("pady", (5, 10)), padx=grid_opts.get("padx", 10),
                   columnspan=grid_opts.get("columnspan", 1))
        return label
    
    def create_label(self, text: str, row: int, column: int = 0, **kwargs) -> ttk.Label:
        grid_opts = self._grid_opts(kwargs)
        label = ttk.Label(self, text=text, style="Normal.TLabel", **kwargs)
        label.grid(row=row, column=column, sticky=grid_opts.get("sticky", "w"),
                   pady=grid_opts.get("pady", 2), padx=grid_opts.get("padx", 10),
                   columnspan=grid_opts.get("columnspan", 1))
        return label
    
    def create_entry(self, row: int, column: int = 0, width: int = 30, **kwargs) -> ttk.Entry:
        grid_opts = self._grid_opts(kwargs)
        entry = ttk.Entry(self, width=width, style="Input.TEntry", **kwargs)
        entry.grid(row=row, column=column, sticky=grid_opts.get("sticky", "w"),
                   pady=grid_opts.get("pady", 2), padx=grid_opts.get("padx", 10),
                   columnspan=grid_opts.get("columnspan", 1))
        return entry
    
    def create_combobox(self, values: List[str], row: int, column: int = 0, width: int = 30, **kwargs) -> ttk.Combobox:
        grid_opts = self._grid_opts(kwargs)
        combobox = ttk.Combobox(self, values=values, width=width, style="Custom.TCombobox", state="readonly", **kwargs)
        combobox.grid(row=row, column=column, sticky=grid_opts.get("sticky", "w"),
                      pady=grid_opts.get("pady", 2), padx=grid_opts.get("padx", 10),
                      columnspan=grid_opts.get("columnspan", 1))
        return combobox
    
    def create_button(self, text: str, row: int, column: int = 0, command=None, style: str = "Primary.TButton", **kwargs) -> ttk.Button:
        grid_opts = self._grid_opts(kwargs)
        button = ttk.Button(self, text=text, command=command, style=style, **kwargs)
        button.grid(row=row, column=column, sticky=grid_opts.get("sticky", "w"),
                    pady=grid_opts.get("pady", 5), padx=grid_opts.get("padx", 10),
                    columnspan=grid_opts.get("columnspan", 1))
        return button
    
    def create_table(self, columns: List[str], row: int, column: int = 0, height: int = 15, **kwargs) -> ttk.Treeview:
        grid_opts = self._grid_opts(kwargs)
        table_frame = ttk.Frame(self)
        table_frame.grid(row=row, column=column, sticky=grid_opts.get("sticky", "nsew"),
                         pady=grid_opts.get("pady", 5), padx=grid_opts.get("padx", 10),
                         columnspan=grid_opts.get("columnspan", 1))
        v_scrollbar = ttk.Scrollbar(table_frame, orient="vertical")
        v_scrollbar.pack(side="right", fill="y")
        h_scrollbar = ttk.Scrollbar(table_frame, orient="horizontal")
        h_scrollbar.pack(side="bottom", fill="x")
        table = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            height=height,
            yscrollcommand=v_scrollbar.set,
            xscrollcommand=h_scrollbar.set,
            **kwargs
        )
        table.pack(side="left", fill="both", expand=True)
        v_scrollbar.config(command=table.yview)
        h_scrollbar.config(command=table.xview)
        for col in columns:
            table.heading(col, text=col.title())
            table.column(col, width=100, minwidth=50)
        
        return table
    
    def show_message(self, title: str, message: str, type: str = "info"):
        parent = app_context.get_main_window()
        return utils.show_message(parent, title, message, type)
    
    def clear_form(self) -> None:
        for widget_name, widget in self.widgets.items():
            if isinstance(widget, (ttk.Entry, ttk.Combobox)):
                widget.delete(0, tk.END)
            elif isinstance(widget, ttk.Text):
                widget.delete(1.0, tk.END)
    
    def validate_required_fields(self, fields: Dict[str, str]) -> bool:
        for field_name, field_value in fields.items():
            if not field_value or not field_value.strip():
                self.show_message("Error de Validación", f"El campo {field_name} es requerido", "error")
                return False
        return True
    
    def on_show(self) -> None:
        logger.debug(f"Vista {self.__class__.__name__} mostrada")
    
    def on_hide(self) -> None:
        logger.debug(f"Vista {self.__class__.__name__} ocultada")