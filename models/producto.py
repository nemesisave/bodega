from dataclasses import dataclass
from datetime import datetime
from typing import ClassVar, Dict, Optional

from core.logger import logger


@dataclass
class Producto:
    """Modelo de producto en catálogo."""

    DEFAULT_STOCK_MINIMO: ClassVar[int] = 10
    DEFAULT_STOCK_MAXIMO: ClassVar[int] = 100

    id: Optional[int] = None
    codigo: str = ""
    nombre: str = ""
    descripcion: str = ""
    categoria: str = ""
    precio_compra: float = 0.0
    precio_venta: float = 0.0
    stock_actual: int = 0
    stock_minimo: int = DEFAULT_STOCK_MINIMO
    stock_maximo: int = DEFAULT_STOCK_MAXIMO
    proveedor_id: Optional[int] = None
    activo: bool = True
    created_at: Optional[datetime] = None

    @property
    def margen_ganancia(self) -> float:
        """Entrega el margen porcentual respecto al precio de compra."""
        if self.precio_compra <= 0:
            return 0.0
        return round(((self.precio_venta - self.precio_compra) / self.precio_compra) * 100, 2)

    @property
    def necesita_reposicion(self) -> bool:
        """Indica si el stock actual está en o bajo el mínimo permitido."""
        return self.stock_actual <= self.stock_minimo

    @property
    def sobre_stock(self) -> bool:
        """Indica si el stock actual supera el máximo esperado."""
        return self.stock_actual > self.stock_maximo

    def actualizar_stock(self, delta: int, respetar_limites: bool = False) -> None:
        """Modifica el stock en base al delta entregado."""
        nuevo_stock = self.stock_actual + delta
        if respetar_limites:
            nuevo_stock = max(0, min(nuevo_stock, self.stock_maximo))
        self.stock_actual = nuevo_stock

    def to_dict(self) -> Dict[str, object]:
        """Convierte el producto a un diccionario serializable."""
        return {
            "id": self.id,
            "codigo": self.codigo,
            "nombre": self.nombre,
            "descripcion": self.descripcion,
            "categoria": self.categoria,
            "precio_compra": self.precio_compra,
            "precio_venta": self.precio_venta,
            "stock_actual": self.stock_actual,
            "stock_minimo": self.stock_minimo,
            "stock_maximo": self.stock_maximo,
            "proveedor_id": self.proveedor_id,
            "activo": self.activo,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, object]) -> "Producto":
        """Construye una instancia a partir de un diccionario compatible."""
        created_at = cls._parse_datetime(data.get("created_at"))

        try:
            return cls(
                id=data.get("id"),
                codigo=str(data.get("codigo", "")),
                nombre=str(data.get("nombre", "")),
                descripcion=str(data.get("descripcion", "")),
                categoria=str(data.get("categoria", "")),
                precio_compra=float(data.get("precio_compra", 0) or 0),
                precio_venta=float(data.get("precio_venta", 0) or 0),
                stock_actual=int(data.get("stock_actual", 0) or 0),
                stock_minimo=int(data.get("stock_minimo", cls.DEFAULT_STOCK_MINIMO) or cls.DEFAULT_STOCK_MINIMO),
                stock_maximo=int(data.get("stock_maximo", cls.DEFAULT_STOCK_MAXIMO) or cls.DEFAULT_STOCK_MAXIMO),
                proveedor_id=data.get("proveedor_id"),
                activo=bool(data.get("activo", True)),
                created_at=created_at,
            )
        except (TypeError, ValueError) as exc:
            logger.error("No se pudo construir Producto desde data=%s: %s", data, exc)
            raise

    @staticmethod
    def _parse_datetime(value: Optional[object]) -> Optional[datetime]:
        if not value:
            return None
        if isinstance(value, datetime):
            return value
        try:
            return datetime.fromisoformat(str(value))
        except (ValueError, TypeError) as exc:
            logger.warning("Fecha inválida para Producto: %s", exc)
            return None