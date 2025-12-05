from abc import ABC, abstractmethod
from typing import Optional, Any, Dict, List
from core.logger import logger
from app.app_context import app_context

class BaseController(ABC):
    def __init__(self) -> None:
        self.view: Optional[Any] = None
        self._initialized: bool = False

    def initialize(self) -> None:
        if not self._initialized:
            try:
                self._load_initial_data()
                self._initialized = True
                logger.debug(f"Controlador {self.__class__.__name__} inicializado")
            except Exception as e:
                logger.error(f"Error inicializando controlador {self.__class__.__name__}: {e}", exc_info=True)
                raise
    
    @abstractmethod
    def _load_initial_data(self) -> None:
        pass
    
    def set_view(self, view: Any) -> None:
        self.view = view
    
    def handle_navigation(self, target: str, **kwargs: Any) -> None:
        from app.router import router
        router.navigate_to(target, **kwargs)
    
    def show_message(self, title: str, message: str, type: str = "info") -> Optional[Any]:
        if self.view:
            return self.view.show_message(title, message, type)
        return None
    
    def validate_input(self, data: Dict[str, Any], required_fields: List[str]) -> bool:
        for field in required_fields:
            if field not in data or not data[field]:
                self.show_message("Error de Validación", f"El campo {field} es requerido", "error")
                return False
        return True
    
    def format_currency(self, amount: float) -> str:
        from core.utils import utils
        return utils.format_currency(amount)
    
    def format_rut(self, rut: str) -> str:
        from core.utils import utils
        return utils.format_rut(rut)
    
    def get_user_session(self) -> Dict[str, Any]:
        return app_context.get_user_session()