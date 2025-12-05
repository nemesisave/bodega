import tkinter as tk
from typing import Any, Dict, Optional

from core.auth import AuthService
from core.logger import logger


class AppContext:
    _instance: "Optional[AppContext]" = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if getattr(self, "_initialized", False):
            return
        self._data: Dict[str, Any] = {}
        self._main_window: Optional[tk.Tk] = None
        self._current_view: Optional[tk.Frame] = None
        self._initialized = True

    def set_main_window(self, window: tk.Tk) -> None:
        self._main_window = window

    def get_main_window(self) -> Optional[tk.Tk]:
        return self._main_window

    def set_current_view(self, view: tk.Frame) -> None:
        self._current_view = view

    def get_current_view(self) -> Optional[tk.Frame]:
        return self._current_view

    def set_data(self, key: str, value: Any) -> None:
        self._data[key] = value

    def get_data(self, key: str, default: Any = None) -> Any:
        return self._data.get(key, default)

    def remove_data(self, key: str) -> None:
        self._data.pop(key, None)

    def clear_context(self) -> None:
        self._data.clear()
        self._current_view = None
        logger.info("Contexto de aplicación limpiado")

    def get_user_session(self) -> Dict[str, Any]:
        current_user = AuthService.get_current_user()
        return {
            "usuario": current_user,
            "authenticated": AuthService.is_authenticated(),
            "is_admin": bool(current_user and getattr(current_user, "rol", None) == "admin"),
        }


app_context: AppContext = AppContext()