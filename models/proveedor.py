from dataclasses import dataclass
from datetime import datetime
from typing import ClassVar, Dict, Optional

from core.logger import logger
from core.security import security


@dataclass
class Proveedor:
    """Representa un proveedor registrado en el sistema."""

    CAMPOS_TEXTO: ClassVar[tuple[str, ...]] = (
        "nombre",
        "rut",
        "direccion",
        "telefono",
        "email",
        "producto_principal",
    )

    id: Optional[int] = None
    nombre: str = ""
    rut: str = ""
    direccion: str = ""
    telefono: str = ""
    email: str = ""
    producto_principal: str = ""
    activo: bool = True
    created_at: Optional[datetime] = None

    def __post_init__(self) -> None:
        self._normalize_strings()
        self._validate_identificacion()
        self._validate_email()

    def _normalize_strings(self) -> None:
        for campo in self.CAMPOS_TEXTO:
            valor = getattr(self, campo)
            if isinstance(valor, str):
                setattr(self, campo, valor.strip())

    def _validate_identificacion(self) -> None:
        if not self.rut:
            return
        valido = security.validate_ruc(self.rut) or security.validate_rut(self.rut)
        if not valido:
            logger.warning(
                "Documento inválido para proveedor '%s': %s",
                self.nombre or self.id,
                self.rut,
            )

    def _validate_email(self) -> None:
        if self.email and not security.validate_email(self.email):
            logger.warning("Email inválido para proveedor '%s': %s", self.nombre or self.id, self.email)

    @property
    def es_contactable(self) -> bool:
        """Indica si el proveedor tiene un medio de contacto válido."""
        return bool(self.email or self.telefono)

    def to_dict(self) -> Dict[str, object]:
        """Serializa la instancia para transporte o persistencia."""
        return {
            "id": self.id,
            "nombre": self.nombre,
            "rut": self.rut,
            "direccion": self.direccion,
            "telefono": self.telefono,
            "email": self.email,
            "producto_principal": self.producto_principal,
            "activo": self.activo,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, object]) -> "Proveedor":
        """Construye un proveedor desde un diccionario compatible."""
        created_at = cls._parse_datetime(data.get("created_at"))
        return cls(
            id=data.get("id"),
            nombre=str(data.get("nombre", "")),
            rut=str(data.get("rut", "")),
            direccion=str(data.get("direccion", "")),
            telefono=str(data.get("telefono", "")),
            email=str(data.get("email", "")),
            producto_principal=str(data.get("producto_principal", "")),
            activo=bool(data.get("activo", True)),
            created_at=created_at,
        )

    @staticmethod
    def _parse_datetime(value: Optional[object]) -> Optional[datetime]:
        if not value:
            return None
        if isinstance(value, datetime):
            return value
        try:
            return datetime.fromisoformat(str(value))
        except (ValueError, TypeError) as exc:
            logger.warning("Fecha inválida para proveedor: %s", exc)
            return None