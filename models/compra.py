from dataclasses import dataclass, field
from datetime import datetime
from typing import ClassVar, Iterable, List, Optional


@dataclass
class DetalleCompra:
    """Representa una línea dentro de una compra."""

    id: Optional[int] = None
    compra_id: Optional[int] = None
    producto_id: int = 0
    cantidad: int = 0
    precio_unitario: float = 0.0
    total_linea: float = 0.0

    def __post_init__(self) -> None:
        if not self.total_linea:
            self.calcular_total()

    def calcular_total(self) -> float:
        """Calcula y retorna el total de la línea."""
        self.total_linea = round(self.cantidad * self.precio_unitario, 2)
        return self.total_linea


@dataclass
class Compra:
    """Modelo de compra con sus totales y detalles asociados."""

    DEFAULT_IVA_PERCENT: ClassVar[float] = 0.18

    id: Optional[int] = None
    numero_factura: str = ""
    fecha: Optional[datetime] = None
    proveedor_id: int = 0
    subtotal: float = 0.0
    iva: float = 0.0
    total: float = 0.0
    usuario_id: int = 0
    created_at: Optional[datetime] = None
    detalles: List[DetalleCompra] = field(default_factory=list)

    def agregar_detalle(self, detalle: DetalleCompra) -> None:
        """Agrega un detalle y alinea su compra asociada."""
        detalle.compra_id = self.id
        detalle.calcular_total()
        self.detalles.append(detalle)

    def agregar_detalles(self, detalles: Iterable[DetalleCompra]) -> None:
        """Permite agregar múltiples detalles de una sola vez."""
        for detalle in detalles:
            self.agregar_detalle(detalle)

    def calcular_totales(self, iva_percent: Optional[float] = None) -> None:
        """Actualiza subtotal, IVA y total utilizando la tasa indicada."""
        tasa = self.DEFAULT_IVA_PERCENT if iva_percent is None else iva_percent
        self.subtotal = sum(detalle.calcular_total() for detalle in self.detalles)
        self.iva = round(self.subtotal * tasa, 2)
        self.total = round(self.subtotal + self.iva, 2)

    def to_dict(self) -> dict:
        """Serializa la compra para transporte o persistencia."""
        return {
            "id": self.id,
            "numero_factura": self.numero_factura,
            "fecha": self.fecha.isoformat() if self.fecha else None,
            "proveedor_id": self.proveedor_id,
            "subtotal": self.subtotal,
            "iva": self.iva,
            "total": self.total,
            "usuario_id": self.usuario_id,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "detalles": [
                {
                    "id": detalle.id,
                    "compra_id": detalle.compra_id,
                    "producto_id": detalle.producto_id,
                    "cantidad": detalle.cantidad,
                    "precio_unitario": detalle.precio_unitario,
                    "total_linea": detalle.total_linea,
                }
                for detalle in self.detalles
            ],
        }