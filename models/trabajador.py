from dataclasses import dataclass
from datetime import date, datetime
from typing import ClassVar, Dict, Optional, Union

from core.logger import logger
from core.security import security

DateInput = Union[date, datetime, str]


@dataclass
class Trabajador:
    """Modelo de trabajador con helpers de validación y serialización."""

    CAMPOS_TEXTO: ClassVar[tuple[str, ...]] = (
        "rut",
        "nombre",
        "apellido",
        "cargo",
        "telefono",
        "email",
    )

    id: Optional[int] = None
    rut: str = ""
    nombre: str = ""
    apellido: str = ""
    cargo: str = ""
    telefono: str = ""
    email: str = ""
    salario: float = 0.0
    fecha_contratacion: Optional[date] = None
    activo: bool = True
    created_at: Optional[datetime] = None

    def __post_init__(self) -> None:
        self._normalize_strings()
        self._validate_identificadores()
        self._normalizar_salario()

    def _normalize_strings(self) -> None:
        for campo in self.CAMPOS_TEXTO:
            valor = getattr(self, campo)
            if isinstance(valor, str):
                setattr(self, campo, valor.strip())

    def _validate_identificadores(self) -> None:
        if self.rut and not security.validate_rut(self.rut):
            logger.warning("RUT inválido para trabajador '%s': %s", self.nombre_completo or self.id, self.rut)
        if self.email and not security.validate_email(self.email):
            logger.warning("Email inválido para trabajador '%s': %s", self.nombre_completo or self.id, self.email)

    def _normalizar_salario(self) -> None:
        try:
            self.salario = round(float(self.salario), 2)
        except (TypeError, ValueError):
            logger.warning("Salario inválido para trabajador '%s'. Reset a 0.", self.nombre_completo or self.id)
            self.salario = 0.0

    @property
    def nombre_completo(self) -> str:
        return " ".join(part for part in (self.nombre, self.apellido) if part).strip()

    @property
    def es_contactable(self) -> bool:
        return bool(self.email or self.telefono)

    def to_dict(self) -> Dict[str, object]:
        """Convierte el trabajador a un diccionario serializable."""
        return {
            "id": self.id,
            "rut": self.rut,
            "nombre": self.nombre,
            "apellido": self.apellido,
            "cargo": self.cargo,
            "telefono": self.telefono,
            "email": self.email,
            "salario": self.salario,
            "fecha_contratacion": self.fecha_contratacion.isoformat() if self.fecha_contratacion else None,
            "activo": self.activo,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, object]) -> "Trabajador":
        """Crea una instancia desde un diccionario compatible."""
        fecha_contratacion = cls._parse_date(data.get("fecha_contratacion"))
        created_at = cls._parse_datetime(data.get("created_at"))
        return cls(
            id=data.get("id"),
            rut=str(data.get("rut", "")),
            nombre=str(data.get("nombre", "")),
            apellido=str(data.get("apellido", "")),
            cargo=str(data.get("cargo", "")),
            telefono=str(data.get("telefono", "")),
            email=str(data.get("email", "")),
            salario=data.get("salario", 0) or 0,
            fecha_contratacion=fecha_contratacion,
            activo=bool(data.get("activo", True)),
            created_at=created_at,
        )

    @staticmethod
    def _parse_date(value: Optional[DateInput]) -> Optional[date]:
        if not value:
            return None
        if isinstance(value, date) and not isinstance(value, datetime):
            return value
        if isinstance(value, datetime):
            return value.date()
        try:
            return date.fromisoformat(str(value))
        except (ValueError, TypeError) as exc:
            logger.warning("Fecha de contratación inválida: %s", exc)
            return None

    @staticmethod
    def _parse_datetime(value: Optional[Union[str, datetime]]) -> Optional[datetime]:
        if not value:
            return None
        if isinstance(value, datetime):
            return value
        try:
            return datetime.fromisoformat(str(value))
        except (ValueError, TypeError) as exc:
            logger.warning("Fecha de creación inválida: %s", exc)
            return None