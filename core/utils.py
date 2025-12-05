import re
from datetime import date, datetime
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from tkinter import Misc, messagebox
from typing import ClassVar, Literal, Optional, Union

from .logger import logger

MessageType = Literal["info", "warning", "error", "question"]
Numeric = Union[int, float, Decimal, str]
DateLike = Union[date, datetime, str]

class Utils:
    """Colección de utilidades reutilizables para la aplicación."""

    _CURRENCY_SYMBOL: ClassVar[str] = "$"
    _CURRENCY_QUANTIZE: ClassVar[Decimal] = Decimal("1")
    _DATE_FORMATS: ClassVar[tuple[str, ...]] = ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y")
    _OUTPUT_DATE_FORMAT: ClassVar[str] = "%d/%m/%Y"
    _EMAIL_REGEX: ClassVar[re.Pattern[str]] = re.compile(r"^[\w\.-]+@[\w\.-]+\.[a-zA-Z]{2,}$")
    _RUT_GROUP_SIZE: ClassVar[int] = 3
    
    @staticmethod
    def _to_decimal(amount: Numeric) -> Decimal:
        return Decimal(str(amount))
    
    @classmethod
    def format_currency(cls, amount: Optional[Numeric]) -> str:
        """Formatea números como moneda chilena con separador de miles."""
        if amount is None:
            return f"{cls._CURRENCY_SYMBOL}0"
        try:
            value = cls._to_decimal(amount).quantize(cls._CURRENCY_QUANTIZE, rounding=ROUND_HALF_UP)
        except (InvalidOperation, ValueError, TypeError) as exc:
            logger.warning("Valor inválido para format_currency: %s", exc)
            return f"{cls._CURRENCY_SYMBOL}0"
        formatted = f"{value:,.0f}".replace(",", ".")
        return f"{cls._CURRENCY_SYMBOL}{formatted}"
    
    @classmethod
    def format_rut(cls, rut: Optional[str]) -> str:
        """Formatea el RUT chileno añadiendo puntos y dígito verificador."""
        if not rut:
            return ""
        cleaned = rut.upper().replace(".", "").replace("-", "").strip()
        if len(cleaned) < 2:
            return cleaned

        cuerpo, dv = cleaned[:-1], cleaned[-1]
        grupos = []
        while cuerpo:
            grupos.insert(0, cuerpo[-cls._RUT_GROUP_SIZE :])
            cuerpo = cuerpo[:-cls._RUT_GROUP_SIZE]
        cuerpo_formateado = ".".join(grupos)
        return f"{cuerpo_formateado}-{dv}"

    @classmethod
    def parse_date(cls, date_input: DateLike) -> date:
        """Convierte distintas representaciones de fecha a date."""
        if isinstance(date_input, datetime):
            return date_input.date()
        if isinstance(date_input, date):
            return date_input

        if not isinstance(date_input, str):
            raise ValueError("El valor proporcionado no es una fecha válida")

        for fmt in cls._DATE_FORMATS:
            try:
                return datetime.strptime(date_input.strip(), fmt).date()
            except ValueError:
                continue
        logger.error("Formato de fecha no reconocido: %s", date_input)
        raise ValueError(f"Formato de fecha no reconocido: {date_input}")
    
    @staticmethod
    def format_date(date_obj: Optional[DateLike]) -> str:
        """Entrega la fecha en formato dd/mm/YYYY."""
        if date_obj is None:
            return ""
        if isinstance(date_obj, str):
            return date_obj
        try:
            normalized = Utils.parse_date(date_obj)
        except ValueError:
            return ""
        return normalized.strftime(Utils._OUTPUT_DATE_FORMAT)
    
    @staticmethod
    def show_message(
        parent: Optional[Misc],
        title: str,
        message: str,
        message_type: MessageType = "info",
    ) -> Optional[bool]:
        """Muestra un cuadro de diálogo estándar y retorna respuesta en preguntas."""
        dialogs = {
            "info": messagebox.showinfo,
            "warning": messagebox.showwarning,
            "error": messagebox.showerror,
            "question": messagebox.askyesno,
        }
        dialog = dialogs.get(message_type)
        if not dialog:
            logger.warning("Tipo de mensaje no soportado: %s", message_type)
            return None
        return dialog(title, message, parent=parent)
    
    @staticmethod
    def validate_email(email: Optional[str]) -> bool:
        """Valida el formato general de un correo electrónico."""
        if not email:
            return False
        return bool(Utils._EMAIL_REGEX.match(email.strip()))
    
    @staticmethod
    def calculate_age(birth_date: DateLike) -> int:
        """Calcula la edad a partir de la fecha de nacimiento."""
        birth = Utils.parse_date(birth_date)
        today = date.today()
        return today.year - birth.year - ((today.month, today.day) < (birth.month, birth.day))
    
    @staticmethod
    def center_window(window: Misc, width: Optional[int] = None, height: Optional[int] = None) -> None:
        """Centra una ventana de Tkinter en la pantalla."""
        window.update_idletasks()
        if width is not None and height is not None:
            w, h = width, height
        else:
            w, h = window.winfo_width(), window.winfo_height()

        screen_width = window.winfo_screenwidth()
        screen_height = window.winfo_screenheight()
        x = (screen_width // 2) - (w // 2)
        y = (screen_height // 2) - (h // 2)
        window.geometry(f"{w}x{h}+{x}+{y}")

# Instancia global
utils = Utils()