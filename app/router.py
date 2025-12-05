from typing import Dict, Optional, Type, Any
import tkinter as tk
from core.logger import logger
from core.auth import AuthService
from app.app_context import app_context


class Router:
    def __init__(self) -> None:
        self.routes: Dict[str, Dict[str, Any]] = {}
        self.current_route: Optional[str] = None
        self.route_params: Dict[str, Any] = {}

    def register_route(self, name: str, view_class: Type, controller_class: Optional[Type] = None) -> None:
        self.routes[name] = {"view_class": view_class, "controller_class": controller_class}
        logger.debug("Ruta registrada: %s", name)

    def navigate_to(self, route_name: str, **kwargs: Any) -> None:
        if route_name not in self.routes:
            logger.error("Ruta no encontrada: %s", route_name)
            return

        if route_name != "login" and not AuthService.is_authenticated():
            logger.warning("Intento de acceso a ruta protegida sin autenticación")
            self.navigate_to("login")
            return

        try:
            current_view = app_context.get_current_view()
            if current_view:
                try:
                    getattr(current_view, "on_hide", lambda: None)()
                except Exception:
                    logger.exception("Error al ejecutar on_hide de la vista actual")
                try:
                    current_view.grid_forget()
                except Exception:
                    try:
                        current_view.pack_forget()
                    except Exception:
                        pass

            self.route_params = kwargs
            self.current_route = route_name

            route_info = self.routes[route_name]
            view_class = route_info["view_class"]
            controller_class = route_info.get("controller_class")

            main_window = app_context.get_main_window()

            controller = None
            if controller_class:
                controller = controller_class()
                controller.initialize()

            if main_window:
                if route_name != "login":
                    self._ensure_menu_shown(main_window)
                else:
                    self._ensure_menu_hidden(main_window)

            parent = main_window if main_window is not None else tk.Tk()
            view = view_class(parent, controller)

            if controller:
                controller.set_view(view)

            try:
                if route_name == "dashboard" and main_window is not None:
                    self._maximize_window(main_window)
                    try:
                        main_window.grid_columnconfigure(0, weight=0)
                        main_window.grid_columnconfigure(1, weight=1)
                    except Exception:
                        logger.debug("No se pudo configurar columnas del main_window")
                    view.grid(row=0, column=1, sticky="nsew")
                else:
                    view.grid(row=0, column=1, sticky="nsew")
            except Exception:
                try:
                    view.pack(fill="both", expand=True)
                except Exception:
                    logger.exception("No fue posible colocar la vista en la ventana")

            app_context.set_current_view(view)

            try:
                mb = getattr(main_window, "_menu_bar", None)
                if mb and hasattr(mb, "highlight_current_route"):
                    mb.highlight_current_route(route_name)
            except Exception:
                logger.debug("No se pudo resaltar la ruta en la barra de menú")

            try:
                getattr(view, "on_show", lambda: None)()
            except Exception:
                logger.exception("Error en on_show de la vista")

            self._update_window_title(route_name)
            logger.info("Navegación a: %s", route_name)

        except Exception as e:
            logger.error("Error en navegación a %s: %s", route_name, e, exc_info=True)
            self.show_error("Error de Navegación", f"No se pudo cargar la vista: {route_name}")

    def _ensure_menu_shown(self, main_window: tk.Tk) -> None:
        try:
            mb = getattr(main_window, "_menu_bar", None)
            if mb:
                return
            from ui.components.menu_bar import MenuBar

            mb = MenuBar(main_window)
            main_window._menu_bar = mb
            try:
                mb.grid(row=0, column=0, sticky="nswe", padx=5, pady=5)
            except Exception:
                try:
                    mb.pack(side="left", fill="y")
                except Exception:
                    logger.debug("No se pudo colocar la barra de menú con grid ni pack")
        except Exception:
            logger.exception("Error al mostrar la barra de menú")

    def _ensure_menu_hidden(self, main_window: tk.Tk) -> None:
        try:
            mb = getattr(main_window, "_menu_bar", None)
            if mb:
                try:
                    mb.destroy()
                except Exception:
                    logger.debug("No se pudo destruir la barra de menú")
                main_window._menu_bar = None
        except Exception:
            logger.exception("Error al ocultar la barra de menú")

    def _maximize_window(self, main_window: tk.Tk) -> None:
        try:
            main_window.state("zoomed")
        except Exception:
            try:
                main_window.attributes("-zoomed", True)
            except Exception:
                pass

    def _update_window_title(self, route_name: str) -> None:
        main_window = app_context.get_main_window()
        if not main_window:
            return

        titles = {
            "login": "Iniciar Sesión",
            "dashboard": "Dashboard Principal",
            "empresa": "Información de la Empresa",
            "trabajadores": "Gestión de Trabajadores",
            "proveedores": "Gestión de Proveedores",
            "ventas": "Registro de Ventas",
            "compras": "Registro de Compras",
            "inventario": "Gestión de Inventario",
            "stock": "Control de Stock",
        }

        base_title = "Doña Rosa - Sistema de Gestión"
        route_title = titles.get(route_name, "Sistema de Gestión")
        try:
            main_window.title(f"{base_title} | {route_title}")
        except Exception:
            logger.debug("No se pudo actualizar el título de la ventana")

    def show_error(self, title: str, message: str) -> None:
        from core.utils import utils

        main_window = app_context.get_main_window()
        utils.show_message(main_window, title, message, "error")

    def show_message(self, title: str, message: str, type: str = "info") -> Optional[bool]:
        from core.utils import utils

        main_window = app_context.get_main_window()
        return utils.show_message(main_window, title, message, type)

    def get_current_route(self) -> Optional[str]:
        return self.current_route

    def get_route_param(self, key: str, default: Any = None) -> Any:
        return self.route_params.get(key, default)


# Instancia global del router
router = Router()