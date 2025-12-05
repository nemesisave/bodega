from dataclasses import dataclass
from datetime import datetime
from typing import ClassVar, Dict, Optional

from core.logger import logger
from core.security import security


@dataclass
class Usuario:
    """Modelo de usuario del sistema con validaciones básicas."""

    ROLES_VALIDOS: ClassVar[set[str]] = {"admin", "trabajador", "supervisor"}

    id: Optional[int] = None
    username: str = ""
    password_hash: str = ""
    nombre: str = ""
    email: str = ""
    rol: str = "trabajador"
    activo: bool = True
    created_at: Optional[datetime] = None

    def __post_init__(self) -> None:
        self.username = self._clean_str(self.username)
        self.nombre = self._clean_str(self.nombre)
        self.email = self._clean_str(self.email)
        self._validate_email()
        self._validate_rol()

    def _validate_email(self) -> None:
        if self.email and not security.validate_email(self.email):
            logger.warning("Email inválido para usuario '%s': %s", self.username or self.id, self.email)

    def _validate_rol(self) -> None:
        if self.rol not in self.ROLES_VALIDOS:
            logger.warning("Rol no reconocido para usuario '%s': %s", self.username or self.id, self.rol)

    def to_dict(self) -> Dict[str, object]:
        """Convierte la instancia a un diccionario serializable."""
        return {
            "id": self.id,
            "username": self.username,
            "nombre": self.nombre,
            "email": self.email,
            "rol": self.rol,
            "activo": self.activo,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, object]) -> "Usuario":
        """Construye un usuario desde un diccionario compatible."""
        created_at = cls._parse_datetime(data.get("created_at"))
        return cls(
            id=data.get("id"),
            username=cls._clean_str(data.get("username")),
            password_hash=cls._clean_str(data.get("password_hash")),
            nombre=cls._clean_str(data.get("nombre")),
            email=cls._clean_str(data.get("email")),
            rol=cls._clean_str(data.get("rol")) or "trabajador",
            activo=cls._parse_bool(data.get("activo", True)),
            created_at=created_at,
        )

    @staticmethod
    def _clean_str(value: Optional[object]) -> str:
        if value is None:
            return ""
        return str(value).strip()

    @staticmethod
    def _parse_datetime(value: Optional[object]) -> Optional[datetime]:
        if not value:
            return None
        if isinstance(value, str) and value.lower() == "none":
            return None
        if isinstance(value, datetime):
            return value
        try:
            return datetime.fromisoformat(str(value))
        except (ValueError, TypeError) as exc:
            logger.warning("Fecha inválida para usuario: %s", exc)
            return None

    @staticmethod
    def _parse_bool(value: Optional[object]) -> bool:
        if isinstance(value, bool):
            return value
        if value is None:
            return False
        if isinstance(value, (int, float)):
            return value != 0
        if isinstance(value, str):
            return value.strip().lower() in {"1", "true", "t", "yes", "si"}
        return bool(value)