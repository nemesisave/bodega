from dataclasses import dataclass, field
from datetime import datetime
from typing import ClassVar, Iterable, List, Optional

from core.logger import logger
from core.security import security


@dataclass
class DetalleVenta:
    """Modelo de detalle asociado a una venta."""

    id: Optional[int] = None
    venta_id: Optional[int] = None
    producto_id: int = 0
    cantidad: int = 0
    precio_unitario: float = 0.0
    total_linea: float = 0.0

    def __post_init__(self) -> None:
        if not self.total_linea:
            self.calcular_total()

    def calcular_total(self) -> float:
        """Calcula y actualiza el total de la línea."""
        self.total_linea = round(self.cantidad * self.precio_unitario, 2)
        return self.total_linea


@dataclass
class Venta:
    """Modelo de venta con utilidades de cálculo y validación básica."""

    DEFAULT_IVA_PERCENT: ClassVar[float] = 0.18

    id: Optional[int] = None
    numero_boleta: str = ""
    fecha: Optional[datetime] = None
    cliente_nombre: str = ""
    cliente_rut: str = ""
    subtotal: float = 0.0
    iva: float = 0.0
    total: float = 0.0
    usuario_id: int = 0
    created_at: Optional[datetime] = None
    detalles: List[DetalleVenta] = field(default_factory=list)

    def __post_init__(self) -> None:
        self.numero_boleta = self.numero_boleta.strip()
        self.cliente_nombre = self.cliente_nombre.strip()
        self.cliente_rut = self.cliente_rut.strip()
        if self.cliente_rut:
            documento = self.cliente_rut.replace("-", "").replace(" ", "")
            if len(documento) == 11 and not security.validate_ruc(documento):
                logger.warning(
                    "RUC de cliente inválido en venta '%s': %s",
                    self.numero_boleta or self.id,
                    self.cliente_rut,
                )

    def agregar_detalle(self, detalle: DetalleVenta) -> None:
        """Agrega un detalle asegurando consistencia en la relación."""
        detalle.venta_id = self.id
        detalle.calcular_total()
        self.detalles.append(detalle)

    def agregar_detalles(self, detalles: Iterable[DetalleVenta]) -> None:
        """Agrega múltiples detalles en una sola operación."""
        for detalle in detalles:
            self.agregar_detalle(detalle)

    def calcular_totales(self, iva_percent: Optional[float] = None) -> None:
        """Recalcula subtotal, IVA y total usando la tasa indicada."""
        tasa = self.DEFAULT_IVA_PERCENT if iva_percent is None else iva_percent
        self.subtotal = sum(detalle.calcular_total() for detalle in self.detalles)
        self.iva = round(self.subtotal * tasa, 2)
        self.total = round(self.subtotal + self.iva, 2)

    def to_dict(self) -> dict:
        """Convierte la venta en un diccionario transportable."""
        return {
            "id": self.id,
            "numero_boleta": self.numero_boleta,
            "fecha": self.fecha.isoformat() if self.fecha else None,
            "cliente_nombre": self.cliente_nombre,
            "cliente_rut": self.cliente_rut,
            "subtotal": self.subtotal,
            "iva": self.iva,
            "total": self.total,
            "usuario_id": self.usuario_id,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "detalles": [
                {
                    "id": detalle.id,
                    "venta_id": detalle.venta_id,
                    "producto_id": detalle.producto_id,
                    "cantidad": detalle.cantidad,
                    "precio_unitario": detalle.precio_unitario,
                    "total_linea": detalle.total_linea,
                }
                for detalle in self.detalles
            ],
        }