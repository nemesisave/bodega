"""Semilla de proveedores peruanos para poblar la grilla de gestión."""
from __future__ import annotations

import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from core.logger import logger
from config.database import db
from models.proveedor import Proveedor
from services.proveedor_service import ProveedorService

PROVIDERS = [
    {
        "nombre": "Distribuidora Andina SAC",
        "rut": "20601234565",
        "direccion": "Av. Argentina 4590, Callao",
        "telefono": "+51 1 613 4500",
        "email": "ventas@distribuidoraandina.pe",
        "producto_principal": "Abarrotes y conservas"
    },
    {
        "nombre": "Lácteos del Valle EIRL",
        "rut": "20458796310",
        "direccion": "Car. Central km 12.5, Ate",
        "telefono": "+51 1 356 7841",
        "email": "pedidos@lacteosdelvalle.pe",
        "producto_principal": "Lácteos refrigerados"
    },
    {
        "nombre": "Bebidas Inka Trading",
        "rut": "20547896549",
        "direccion": "Av. Separadora Industrial 145, La Molina",
        "telefono": "+51 1 248 9000",
        "email": "contacto@inkatrading.pe",
        "producto_principal": "Gaseosas y energizantes"
    },
    {
        "nombre": "Amazon Snacks Company",
        "rut": "20634587951",
        "direccion": "Jr. Iquitos 830, Jesús María",
        "telefono": "+51 1 480 3232",
        "email": "snacks@amazoncompany.pe",
        "producto_principal": "Snacks y frutos secos"
    },
    {
        "nombre": "Costa Verde Pescados SAC",
        "rut": "20569874123",
        "direccion": "Muelle Pesquero 21, Chorrillos",
        "telefono": "+51 1 256 7810",
        "email": "ventas@costaverde.pe",
        "producto_principal": "Conservas y congelados"
    },
    {
        "nombre": "Cafetal Perú Export",
        "rut": "20369874510",
        "direccion": "Av. Arequipa 1890, Lince",
        "telefono": "+51 1 442 9090",
        "email": "comercial@cafetalperu.pe",
        "producto_principal": "Cafés y bebidas calientes"
    },
    {
        "nombre": "Huerta Viva Orgánicos",
        "rut": "20598764132",
        "direccion": "Av. Nicolás Ayllón 3450, Santa Anita",
        "telefono": "+51 1 376 1120",
        "email": "orgánicos@huertaviva.pe",
        "producto_principal": "Frutas y verduras frescas"
    },
    {
        "nombre": "Cordillera Cárnicos",
        "rut": "20621457897",
        "direccion": "Av. Antúnez de Mayolo 745, Los Olivos",
        "telefono": "+51 1 534 2211",
        "email": "logistica@cordilleracarnicos.pe",
        "producto_principal": "Embutidos y carnes frías"
    },
    {
        "nombre": "LimpiaMax Solutions",
        "rut": "20698745232",
        "direccion": "Av. Colonial 1340, Cercado",
        "telefono": "+51 1 328 7788",
        "email": "atencionalcliente@limpiamax.pe",
        "producto_principal": "Limpieza y desinfección"
    },
    {
        "nombre": "Dulce Tradición SAC",
        "rut": "20587412366",
        "direccion": "Av. Universitaria 800, San Miguel",
        "telefono": "+51 1 452 8890",
        "email": "dulces@dulcetradicion.pe",
        "producto_principal": "Dulces y panadería"
    }
]


def provider_exists(ruc: str) -> bool:
    query = "SELECT id FROM proveedores WHERE rut = ?"
    result = db.execute_query(query, (ruc,))
    return bool(result)


def seed_providers() -> None:
    creados = 0
    omitidos = 0

    for data in PROVIDERS:
        if provider_exists(data["rut"]):
            omitidos += 1
            logger.info("Proveedor %s ya existe, se omite", data["rut"])
            continue

        proveedor = Proveedor(
            nombre=data["nombre"],
            rut=data["rut"],
            direccion=data["direccion"],
            telefono=data["telefono"],
            email=data["email"],
            producto_principal=data["producto_principal"],
            activo=True,
        )

        ProveedorService.crear_proveedor(proveedor)
        creados += 1
        logger.info("Proveedor %s registrado", data["nombre"])

    print(f"Proveedores creados: {creados}")
    print(f"Proveedores omitidos: {omitidos}")


if __name__ == "__main__":
    try:
        seed_providers()
    except Exception as exc:
        logger.exception("No se pudo completar la carga de proveedores: %s", exc)
        sys.exit(1)
