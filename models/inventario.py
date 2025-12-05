from dataclasses import dataclass
from datetime import datetime
from typing import ClassVar, Dict, Optional

from core.logger import logger


TIPO_MOVIMIENTO_ENTRADA = "entrada"
TIPO_MOVIMIENTO_SALIDA = "salida"
TIPO_MOVIMIENTO_AJUSTE = "ajuste"


@dataclass
class InventarioMovimiento:
    """Representa una transacción que altera el stock de un producto."""

    TIPOS_VALIDOS: ClassVar[set[str]] = {
        TIPO_MOVIMIENTO_ENTRADA,
        TIPO_MOVIMIENTO_SALIDA,
        TIPO_MOVIMIENTO_AJUSTE,
    }
    REFERENCIAS_VALIDAS: ClassVar[set[str]] = {"venta", "compra", "ajuste"}

    id: Optional[int] = None
    producto_id: int = 0
    tipo: str = ""
    cantidad: int = 0
    cantidad_anterior: int = 0
    cantidad_nueva: Optional[int] = None
    motivo: str = ""
    referencia_id: Optional[int] = None
    referencia_tipo: Optional[str] = None
    usuario_id: int = 0
    created_at: Optional[datetime] = None

    def __post_init__(self) -> None:
        self.tipo = (self.tipo or "").lower()
        if self.tipo and self.tipo not in self.TIPOS_VALIDOS:
            logger.warning("Tipo de movimiento no reconocido: %s", self.tipo)

        if self.referencia_tipo:
            self.referencia_tipo = self.referencia_tipo.lower()
            if self.referencia_tipo not in self.REFERENCIAS_VALIDAS:
                logger.warning("Tipo de referencia no reconocido: %s", self.referencia_tipo)

        if self.cantidad_nueva is None:
            self.cantidad_nueva = self._calcular_cantidad_nueva()

    def _calcular_cantidad_nueva(self) -> int:
        """Calcula una cantidad final tentativa según el tipo de movimiento."""
        anterior = self.cantidad_anterior or 0
        if self.tipo == TIPO_MOVIMIENTO_ENTRADA:
            return anterior + self.cantidad
        if self.tipo == TIPO_MOVIMIENTO_SALIDA:
            return anterior - self.cantidad
        return anterior

    def to_dict(self) -> Dict[str, object]:
        """Serializa el movimiento para transporte o persistencia."""
        return {
            "id": self.id,
            "producto_id": self.producto_id,
            "tipo": self.tipo,
            "cantidad": self.cantidad,
            "cantidad_anterior": self.cantidad_anterior,
            "cantidad_nueva": self.cantidad_nueva,
            "motivo": self.motivo,
            "referencia_id": self.referencia_id,
            "referencia_tipo": self.referencia_tipo,
            "usuario_id": self.usuario_id,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }