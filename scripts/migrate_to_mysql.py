"""
Script de migración de base de datos SQLite a MySQL
Ejecutar este script para migrar todos los datos del sistema a MySQL Workbench
"""

import sqlite3
import pymysql
import os
import sys
from pathlib import Path
from datetime import datetime

# Agregar el directorio raíz al path
sys.path.insert(0, str(Path(__file__).parent.parent))

from config.environment import env
from core.logger import logger


class DatabaseMigration:
    """Manejador de migración de SQLite a MySQL"""
    
    def __init__(self):
        self.sqlite_path = env.database_path
        self.mysql_config = {
            'host': env.mysql_host,
            'port': env.mysql_port,
            'user': env.mysql_user,
            'password': env.mysql_password,
            'database': env.mysql_database,
            'charset': 'utf8mb4'
        }
        
    def verify_mysql_connection(self):
        """Verificar conexión a MySQL"""
        try:
            conn = pymysql.connect(
                host=self.mysql_config['host'],
                port=self.mysql_config['port'],
                user=self.mysql_config['user'],
                password=self.mysql_config['password'],
                charset=self.mysql_config['charset']
            )
            logger.info("✓ Conexión a MySQL exitosa")
            conn.close()
            return True
        except Exception as e:
            logger.error(f"✗ Error al conectar con MySQL: {e}")
            return False
    
    def create_mysql_database(self):
        """Crear la base de datos MySQL si no existe"""
        try:
            conn = pymysql.connect(
                host=self.mysql_config['host'],
                port=self.mysql_config['port'],
                user=self.mysql_config['user'],
                password=self.mysql_config['password'],
                charset=self.mysql_config['charset']
            )
            cursor = conn.cursor()
            
            # Crear base de datos
            cursor.execute(
                f"CREATE DATABASE IF NOT EXISTS `{self.mysql_config['database']}` "
                f"CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
            )
            logger.info(f"✓ Base de datos '{self.mysql_config['database']}' creada/verificada")
            
            conn.close()
            return True
        except Exception as e:
            logger.error(f"✗ Error al crear base de datos: {e}")
            return False
    
    def create_mysql_tables(self):
        """Crear las tablas en MySQL"""
        try:
            conn = pymysql.connect(**self.mysql_config)
            cursor = conn.cursor()
            
            # Tabla de empresas
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS empresas (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    nombre VARCHAR(255) NOT NULL,
                    rut VARCHAR(50) UNIQUE NOT NULL,
                    direccion TEXT,
                    telefono VARCHAR(50),
                    email VARCHAR(100),
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    INDEX idx_rut (rut)
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
            ''')
            
            # Tabla de usuarios
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS usuarios (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    username VARCHAR(50) UNIQUE NOT NULL,
                    password_hash VARCHAR(255) NOT NULL,
                    nombre VARCHAR(100) NOT NULL,
                    email VARCHAR(100),
                    rol VARCHAR(20) NOT NULL,
                    activo BOOLEAN DEFAULT TRUE,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    INDEX idx_username (username),
                    INDEX idx_rol (rol)
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
            ''')
            
            # Tabla de trabajadores
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS trabajadores (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    rut VARCHAR(50) UNIQUE NOT NULL,
                    nombre VARCHAR(100) NOT NULL,
                    apellido VARCHAR(100) NOT NULL,
                    cargo VARCHAR(100) NOT NULL,
                    telefono VARCHAR(50),
                    email VARCHAR(100),
                    salario DECIMAL(10, 2),
                    fecha_contratacion DATE,
                    activo BOOLEAN DEFAULT TRUE,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    INDEX idx_rut (rut),
                    INDEX idx_activo (activo)
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
            ''')
            
            # Tabla de proveedores
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS proveedores (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    nombre VARCHAR(255) NOT NULL,
                    rut VARCHAR(50) UNIQUE NOT NULL,
                    direccion TEXT,
                    telefono VARCHAR(50),
                    email VARCHAR(100),
                    producto_principal VARCHAR(255),
                    activo BOOLEAN DEFAULT TRUE,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    INDEX idx_rut (rut),
                    INDEX idx_activo (activo)
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
            ''')
            
            # Tabla de productos
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS productos (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    codigo VARCHAR(50) UNIQUE NOT NULL,
                    nombre VARCHAR(255) NOT NULL,
                    descripcion TEXT,
                    categoria VARCHAR(100) NOT NULL,
                    precio_compra DECIMAL(10, 2) NOT NULL,
                    precio_venta DECIMAL(10, 2) NOT NULL,
                    stock_actual INT DEFAULT 0,
                    stock_minimo INT DEFAULT 10,
                    stock_maximo INT DEFAULT 100,
                    proveedor_id INT,
                    activo BOOLEAN DEFAULT TRUE,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (proveedor_id) REFERENCES proveedores(id) ON DELETE SET NULL,
                    INDEX idx_codigo (codigo),
                    INDEX idx_categoria (categoria),
                    INDEX idx_activo (activo)
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
            ''')
            
            # Tabla de ventas
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS ventas (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    numero_boleta VARCHAR(50) UNIQUE NOT NULL,
                    fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    cliente_nombre VARCHAR(255),
                    cliente_rut VARCHAR(50),
                    subtotal DECIMAL(10, 2) NOT NULL,
                    iva DECIMAL(10, 2) NOT NULL,
                    total DECIMAL(10, 2) NOT NULL,
                    usuario_id INT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (usuario_id) REFERENCES usuarios(id) ON DELETE RESTRICT,
                    INDEX idx_numero_boleta (numero_boleta),
                    INDEX idx_fecha (fecha),
                    INDEX idx_usuario (usuario_id)
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
            ''')
            
            # Tabla de detalle_ventas
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS detalle_ventas (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    venta_id INT NOT NULL,
                    producto_id INT NOT NULL,
                    cantidad INT NOT NULL,
                    precio_unitario DECIMAL(10, 2) NOT NULL,
                    total_linea DECIMAL(10, 2) NOT NULL,
                    FOREIGN KEY (venta_id) REFERENCES ventas(id) ON DELETE CASCADE,
                    FOREIGN KEY (producto_id) REFERENCES productos(id) ON DELETE RESTRICT,
                    INDEX idx_venta (venta_id),
                    INDEX idx_producto (producto_id)
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
            ''')
            
            # Tabla de compras
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS compras (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    numero_factura VARCHAR(50) UNIQUE NOT NULL,
                    fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    proveedor_id INT NOT NULL,
                    subtotal DECIMAL(10, 2) NOT NULL,
                    iva DECIMAL(10, 2) NOT NULL,
                    total DECIMAL(10, 2) NOT NULL,
                    usuario_id INT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (proveedor_id) REFERENCES proveedores(id) ON DELETE RESTRICT,
                    FOREIGN KEY (usuario_id) REFERENCES usuarios(id) ON DELETE RESTRICT,
                    INDEX idx_numero_factura (numero_factura),
                    INDEX idx_fecha (fecha),
                    INDEX idx_proveedor (proveedor_id)
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
            ''')
            
            # Tabla de detalle_compras
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS detalle_compras (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    compra_id INT NOT NULL,
                    producto_id INT NOT NULL,
                    cantidad INT NOT NULL,
                    precio_unitario DECIMAL(10, 2) NOT NULL,
                    total_linea DECIMAL(10, 2) NOT NULL,
                    FOREIGN KEY (compra_id) REFERENCES compras(id) ON DELETE CASCADE,
                    FOREIGN KEY (producto_id) REFERENCES productos(id) ON DELETE RESTRICT,
                    INDEX idx_compra (compra_id),
                    INDEX idx_producto (producto_id)
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
            ''')
            
            # Tabla de inventario_movimientos
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS inventario_movimientos (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    producto_id INT NOT NULL,
                    tipo VARCHAR(20) NOT NULL,
                    cantidad INT NOT NULL,
                    cantidad_anterior INT NOT NULL,
                    cantidad_nueva INT NOT NULL,
                    motivo TEXT,
                    referencia_id INT,
                    referencia_tipo VARCHAR(20),
                    usuario_id INT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (producto_id) REFERENCES productos(id) ON DELETE RESTRICT,
                    FOREIGN KEY (usuario_id) REFERENCES usuarios(id) ON DELETE RESTRICT,
                    INDEX idx_producto (producto_id),
                    INDEX idx_tipo (tipo),
                    INDEX idx_fecha (created_at)
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
            ''')
            
            conn.commit()
            logger.info("✓ Tablas MySQL creadas exitosamente")
            conn.close()
            return True
            
        except Exception as e:
            logger.error(f"✗ Error al crear tablas: {e}")
            return False
    
    def migrate_data(self):
        """Migrar datos de SQLite a MySQL"""
        if not self.sqlite_path.exists():
            logger.error(f"✗ No se encontró la base de datos SQLite en: {self.sqlite_path}")
            return False
        
        try:
            # Conectar a SQLite
            sqlite_conn = sqlite3.connect(self.sqlite_path)
            sqlite_conn.row_factory = sqlite3.Row
            sqlite_cursor = sqlite_conn.cursor()
            
            # Conectar a MySQL
            mysql_conn = pymysql.connect(**self.mysql_config)
            mysql_cursor = mysql_conn.cursor()
            
            # Lista de tablas a migrar (en orden por dependencias)
            tables = [
                'empresas',
                'usuarios',
                'trabajadores',
                'proveedores',
                'productos',
                'ventas',
                'detalle_ventas',
                'compras',
                'detalle_compras',
                'inventario_movimientos'
            ]
            
            for table in tables:
                try:
                    # Obtener datos de SQLite
                    sqlite_cursor.execute(f"SELECT * FROM {table}")
                    rows = sqlite_cursor.fetchall()
                    
                    if not rows:
                        logger.info(f"  - Tabla '{table}': Sin datos")
                        continue
                    
                    # Obtener nombres de columnas
                    columns = [description[0] for description in sqlite_cursor.description]
                    
                    # Migrar cada fila
                    migrated = 0
                    for row in rows:
                        try:
                            # Convertir Row a dict
                            row_dict = dict(row)
                            
                            # Preparar query de inserción
                            placeholders = ', '.join(['%s'] * len(columns))
                            columns_str = ', '.join([f'`{col}`' for col in columns])
                            query = f"INSERT IGNORE INTO {table} ({columns_str}) VALUES ({placeholders})"
                            
                            # Preparar valores
                            values = [row_dict[col] for col in columns]
                            
                            # Ejecutar inserción
                            mysql_cursor.execute(query, values)
                            migrated += 1
                            
                        except Exception as e:
                            logger.warning(f"    Error migrando fila en '{table}': {e}")
                            continue
                    
                    mysql_conn.commit()
                    logger.info(f"  ✓ Tabla '{table}': {migrated} registros migrados")
                    
                except Exception as e:
                    logger.error(f"  ✗ Error migrando tabla '{table}': {e}")
                    continue
            
            sqlite_conn.close()
            mysql_conn.close()
            
            logger.info("✓ Migración de datos completada")
            return True
            
        except Exception as e:
            logger.error(f"✗ Error durante la migración: {e}")
            return False
    
    def verify_migration(self):
        """Verificar que la migración fue exitosa"""
        try:
            sqlite_conn = sqlite3.connect(self.sqlite_path)
            sqlite_cursor = sqlite_conn.cursor()
            
            mysql_conn = pymysql.connect(**self.mysql_config)
            mysql_cursor = mysql_conn.cursor()
            
            tables = [
                'empresas', 'usuarios', 'trabajadores', 'proveedores',
                'productos', 'ventas', 'detalle_ventas', 'compras',
                'detalle_compras', 'inventario_movimientos'
            ]
            
            logger.info("\n=== Verificación de Migración ===")
            all_match = True
            
            for table in tables:
                # Contar en SQLite
                sqlite_cursor.execute(f"SELECT COUNT(*) FROM {table}")
                sqlite_count = sqlite_cursor.fetchone()[0]
                
                # Contar en MySQL
                mysql_cursor.execute(f"SELECT COUNT(*) FROM {table}")
                mysql_count = mysql_cursor.fetchone()[0]
                
                match = "✓" if sqlite_count == mysql_count else "✗"
                logger.info(f"{match} Tabla '{table}': SQLite={sqlite_count}, MySQL={mysql_count}")
                
                if sqlite_count != mysql_count:
                    all_match = False
            
            sqlite_conn.close()
            mysql_conn.close()
            
            if all_match:
                logger.info("\n✓ La migración se completó correctamente. Todos los registros coinciden.")
            else:
                logger.warning("\n⚠ Algunas tablas tienen diferencias. Revise los logs anteriores.")
            
            return all_match
            
        except Exception as e:
            logger.error(f"✗ Error al verificar migración: {e}")
            return False
    
    def run_migration(self):
        """Ejecutar el proceso completo de migración"""
        logger.info("="*60)
        logger.info("INICIANDO MIGRACIÓN DE SQLITE A MYSQL")
        logger.info("="*60)
        
        # Paso 1: Verificar conexión MySQL
        logger.info("\n[1/5] Verificando conexión a MySQL...")
        if not self.verify_mysql_connection():
            logger.error("Abortando migración: no se pudo conectar a MySQL")
            return False
        
        # Paso 2: Crear base de datos
        logger.info("\n[2/5] Creando base de datos MySQL...")
        if not self.create_mysql_database():
            logger.error("Abortando migración: no se pudo crear la base de datos")
            return False
        
        # Paso 3: Crear tablas
        logger.info("\n[3/5] Creando tablas en MySQL...")
        if not self.create_mysql_tables():
            logger.error("Abortando migración: no se pudieron crear las tablas")
            return False
        
        # Paso 4: Migrar datos
        logger.info("\n[4/5] Migrando datos de SQLite a MySQL...")
        if not self.migrate_data():
            logger.error("Error durante la migración de datos")
            return False
        
        # Paso 5: Verificar migración
        logger.info("\n[5/5] Verificando migración...")
        self.verify_migration()
        
        logger.info("\n" + "="*60)
        logger.info("MIGRACIÓN COMPLETADA")
        logger.info("="*60)
        logger.info("\nPara usar MySQL, configure las siguientes variables de entorno:")
        logger.info(f"  APP_DB_TYPE=mysql")
        logger.info(f"  APP_DB_HOST={self.mysql_config['host']}")
        logger.info(f"  APP_DB_PORT={self.mysql_config['port']}")
        logger.info(f"  APP_DB_USER={self.mysql_config['user']}")
        logger.info(f"  APP_DB_PASSWORD=<su_contraseña>")
        logger.info(f"  APP_DB_NAME={self.mysql_config['database']}")
        
        return True


def main():
    """Función principal"""
    print("\n" + "="*60)
    print("  MIGRACIÓN DE BASE DE DATOS: SQLite → MySQL")
    print("="*60)
    print("\nEste script migrará todos los datos de SQLite a MySQL.")
    print(f"Origen: {env.database_path}")
    print(f"Destino: MySQL en {env.mysql_host}:{env.mysql_port}")
    print(f"Base de datos: {env.mysql_database}")
    
    respuesta = input("\n¿Desea continuar con la migración? (s/n): ")
    
    if respuesta.lower() != 's':
        print("\nMigración cancelada por el usuario.")
        return
    
    migration = DatabaseMigration()
    success = migration.run_migration()
    
    if success:
        print("\n✓ Migración exitosa")
    else:
        print("\n✗ La migración falló. Revise los logs para más detalles.")


if __name__ == "__main__":
    main()
