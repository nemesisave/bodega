"""Carga una colección base de productos típicos de bodega peruana.

Ejecuta: `python scripts/seed_peruvian_products.py`
"""
from __future__ import annotations

import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from core.logger import logger
from config.database import db
from models.producto import Producto
from services.producto_service import ProductoService

PRODUCTS = [
    {
        "codigo": "BEB-COLA-1500",
        "nombre": "Inca Kola 1.5L",
        "descripcion": "Gaseosa tradicional peruana",
        "categoria": "Gaseosas",
        "precio_compra": 4.8,
        "precio_venta": 7.5,
        "stock_actual": 24,
        "stock_minimo": 8,
        "stock_maximo": 72,
    },
    {
        "codigo": "BEB-GASEOSA-MAR",
        "nombre": "Kola Real Roja 2L",
        "descripcion": "Gaseosa familiar",
        "categoria": "Gaseosas",
        "precio_compra": 3.9,
        "precio_venta": 6.5,
        "stock_actual": 18,
        "stock_minimo": 6,
        "stock_maximo": 48,
    },
    {
        "codigo": "BEB-ENER-220",
        "nombre": "Volt 220ml",
        "descripcion": "Energizante para venta rápida",
        "categoria": "Bebidas energéticas",
        "precio_compra": 2.1,
        "precio_venta": 3.5,
        "stock_actual": 30,
        "stock_minimo": 10,
        "stock_maximo": 60,
    },
    {
        "codigo": "ALI-FIDEOS-DON",
        "nombre": "Don Vittorio Tallarín 500g",
        "descripcion": "Fideos de trigo fortificado",
        "categoria": "Alimentos",
        "precio_compra": 2.2,
        "precio_venta": 3.7,
        "stock_actual": 26,
        "stock_minimo": 8,
        "stock_maximo": 60,
    },
    {
        "codigo": "ALI-ARROZ-COSTA",
        "nombre": "Arroz Costeño 5kg",
        "descripcion": "Grano largo y parejo",
        "categoria": "Alimentos",
        "precio_compra": 12.5,
        "precio_venta": 18.9,
        "stock_actual": 14,
        "stock_minimo": 5,
        "stock_maximo": 30,
    },
    {
        "codigo": "ALI-ATUN-FLO",
        "nombre": "Atún Florida 170g",
        "descripcion": "Atún en aceite vegetal",
        "categoria": "Conservas",
        "precio_compra": 4.0,
        "precio_venta": 6.3,
        "stock_actual": 32,
        "stock_minimo": 10,
        "stock_maximo": 80,
    },
    {
        "codigo": "DUL-GAL-CHOK",
        "nombre": "Chokis Clásica",
        "descripcion": "Galleta con chispas de chocolate",
        "categoria": "Dulces",
        "precio_compra": 1.2,
        "precio_venta": 2.0,
        "stock_actual": 40,
        "stock_minimo": 12,
        "stock_maximo": 100,
    },
    {
        "codigo": "DUL-CHOC-KAR",
        "nombre": "Sublime clásico",
        "descripcion": "Chocolate relleno de maní",
        "categoria": "Dulces",
        "precio_compra": 1.4,
        "precio_venta": 2.5,
        "stock_actual": 36,
        "stock_minimo": 10,
        "stock_maximo": 90,
    },
    {
        "codigo": "DUL-CARAM-DOÑA",
        "nombre": "Doña Pepa mini",
        "descripcion": "Galleta bañada y decorada",
        "categoria": "Dulces",
        "precio_compra": 1.6,
        "precio_venta": 2.8,
        "stock_actual": 28,
        "stock_minimo": 8,
        "stock_maximo": 70,
    },
    {
        "codigo": "SNK-PIQUEO-PA",
        "nombre": "Piqueo Snacks personal",
        "descripcion": "Mix de snacks salados",
        "categoria": "Snacks",
        "precio_compra": 2.3,
        "precio_venta": 3.8,
        "stock_actual": 34,
        "stock_minimo": 10,
        "stock_maximo": 80,
    },
    {
        "codigo": "SNK-CHIFLE",
        "nombre": "Chifles Piuranos",
        "descripcion": "Plátano frito artesanal",
        "categoria": "Snacks",
        "precio_compra": 1.8,
        "precio_venta": 3.0,
        "stock_actual": 20,
        "stock_minimo": 6,
        "stock_maximo": 50,
    },
    {
        "codigo": "LAC-LECHE-GLA",
        "nombre": "Leche Gloria entera 1L",
        "descripcion": "Leche UHT enriquecida con vitaminas",
        "categoria": "Lácteos",
        "precio_compra": 3.4,
        "precio_venta": 5.2,
        "stock_actual": 42,
        "stock_minimo": 12,
        "stock_maximo": 96,
    },
    {
        "codigo": "LAC-YOG-LAIVE",
        "nombre": "Yogurt Laive fresa 1L",
        "descripcion": "Yogurt bebible sabor fresa",
        "categoria": "Lácteos",
        "precio_compra": 4.6,
        "precio_venta": 7.2,
        "stock_actual": 25,
        "stock_minimo": 8,
        "stock_maximo": 60,
    },
    {
        "codigo": "BEB-ISOT-GATO",
        "nombre": "Gatorade Lima Limón 500ml",
        "descripcion": "Bebida isotónica para deportistas",
        "categoria": "Bebidas isotónicas",
        "precio_compra": 3.0,
        "precio_venta": 5.0,
        "stock_actual": 30,
        "stock_minimo": 10,
        "stock_maximo": 70,
    },
    {
        "codigo": "BEB-CERV-CUSQ",
        "nombre": "Cusquena dorada six pack",
        "descripcion": "Cerveza premium peruana",
        "categoria": "Cervezas",
        "precio_compra": 18.0,
        "precio_venta": 26.5,
        "stock_actual": 12,
        "stock_minimo": 4,
        "stock_maximo": 24,
    },
    {
        "codigo": "ALI-EMBU-HOTDOG",
        "nombre": "Hot dog Otto Kunz 500g",
        "descripcion": "Embutido premium para sanguches",
        "categoria": "Embutidos",
        "precio_compra": 7.8,
        "precio_venta": 11.9,
        "stock_actual": 18,
        "stock_minimo": 6,
        "stock_maximo": 36,
    },
    {
        "codigo": "ALI-CONG-NUGG",
        "nombre": "Nuggets San Fernando 750g",
        "descripcion": "Nuggets congelados listos para freír",
        "categoria": "Congelados",
        "precio_compra": 14.5,
        "precio_venta": 21.9,
        "stock_actual": 10,
        "stock_minimo": 3,
        "stock_maximo": 24,
    },
    {
        "codigo": "HOG-LIMP-ACE",
        "nombre": "Detergente Ace 1kg",
        "descripcion": "Detergente en polvo para ropa",
        "categoria": "Limpieza",
        "precio_compra": 6.2,
        "precio_venta": 9.5,
        "stock_actual": 28,
        "stock_minimo": 8,
        "stock_maximo": 80,
    },
    {
        "codigo": "HOG-LIMP-CLOR",
        "nombre": "Cloro Sapolio 2L",
        "descripcion": "Cloro multiuso desinfectante",
        "categoria": "Limpieza",
        "precio_compra": 4.1,
        "precio_venta": 6.6,
        "stock_actual": 22,
        "stock_minimo": 6,
        "stock_maximo": 54,
    },
    {
        "codigo": "PAN-BIMBO-ART",
        "nombre": "Pan Bimbo Artesano",
        "descripcion": "Pan molde estilo artesanal",
        "categoria": "Panadería",
        "precio_compra": 6.8,
        "precio_venta": 10.5,
        "stock_actual": 16,
        "stock_minimo": 5,
        "stock_maximo": 36,
    },
    {
        "codigo": "DUL-HEL-CASS",
        "nombre": "Helado Cassinelli 1L",
        "descripcion": "Helado surtido para compartir",
        "categoria": "Helados",
        "precio_compra": 8.9,
        "precio_venta": 13.9,
        "stock_actual": 9,
        "stock_minimo": 3,
        "stock_maximo": 20,
    },
]


def product_exists(code: str) -> bool:
    """Verificar si el código ya está registrado."""
    existing = db.execute_query("SELECT id FROM productos WHERE codigo = ?", (code,))
    return bool(existing)


def seed_products() -> None:
    created = 0
    skipped = 0

    for data in PRODUCTS:
        codigo = data["codigo"]
        if product_exists(codigo):
            skipped += 1
            logger.info("Producto %s ya existe, se omite", codigo)
            continue

        producto = Producto(
            codigo=data["codigo"],
            nombre=data["nombre"],
            descripcion=data["descripcion"],
            categoria=data["categoria"],
            precio_compra=data["precio_compra"],
            precio_venta=data["precio_venta"],
            stock_actual=data["stock_actual"],
            stock_minimo=data["stock_minimo"],
            stock_maximo=data["stock_maximo"],
            proveedor_id=None,
            activo=True,
        )

        ProductoService.crear_producto(producto)
        created += 1
        logger.info("Producto %s insertado", codigo)

    print(f"Productos creados: {created}")
    print(f"Productos omitidos: {skipped}")


if __name__ == "__main__":
    try:
        seed_products()
    except Exception as exc:
        logger.exception("No se pudo completar la carga de productos: %s", exc)
        sys.exit(1)
