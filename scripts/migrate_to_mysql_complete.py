#!/usr/bin/env python3
"""
Script profesional de migración completa de SQLite a MySQL
Migra todos los datos existentes y configura el sistema para usar MySQL
"""
import os
import sys
import sqlite3
import pymysql
from pathlib import Path
from datetime import datetime

# Agregar el directorio raíz al path
sys.path.insert(0, str(Path(__file__).parent.parent))

from core.security import security
from core.logger import logger


class MigracionMySQL:
    """Clase para manejar la migración de SQLite a MySQL"""
    
    def __init__(self):
        self.mysql_config = {
            'host': os.getenv('APP_DB_HOST', 'localhost'),
            'port': int(os.getenv('APP_DB_PORT', '3306')),
            'user': os.getenv('APP_DB_USER', 'root'),
            'password': os.getenv('APP_DB_PASSWORD', ''),
            'database': os.getenv('APP_DB_NAME', 'donarosa')
        }
        self.sqlite_path = Path(__file__).parent.parent / 'data' / 'bodega.db'
        
    def conectar_mysql(self, usar_db=True):
        """Conectar a MySQL"""
        config = self.mysql_config.copy()
        if not usar_db:
            config.pop('database')
        return pymysql.connect(
            host=config['host'],
            port=config['port'],
            user=config['user'],
            password=config['password'],
            database=config.get('database'),
            cursorclass=pymysql.cursors.DictCursor,
            autocommit=True
        )
    
    def crear_base_datos(self):
        """Crear la base de datos MySQL si no existe"""
        print(f"\n[1/6] Creando base de datos '{self.mysql_config['database']}'...")
        try:
            conn = self.conectar_mysql(usar_db=False)
            cursor = conn.cursor()
            cursor.execute(
                f"CREATE DATABASE IF NOT EXISTS `{self.mysql_config['database']}` "
                f"CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
            )
            conn.close()
            print(f"✓ Base de datos '{self.mysql_config['database']}' lista")
            return True
        except Exception as e:
            print(f"✗ Error al crear base de datos: {e}")
            return False
    
    def crear_tablas_mysql(self):
        """Crear todas las tablas en MySQL"""
        print("\n[2/6] Creando estructura de tablas en MySQL...")
        try:
            conn = self.conectar_mysql()
            cursor = conn.cursor()
            
            # Tabla empresas
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS empresas (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    nombre VARCHAR(255) NOT NULL,
                    rut VARCHAR(50) UNIQUE NOT NULL,
                    direccion TEXT,
                    telefono VARCHAR(50),
                    email VARCHAR(255),
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    INDEX idx_rut (rut)
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
            ''')
            
            # Tabla usuarios
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS usuarios (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    username VARCHAR(150) UNIQUE NOT NULL,
                    password_hash VARCHAR(255) NOT NULL,
                    nombre VARCHAR(255) NOT NULL,
                    email VARCHAR(255),
                    rol VARCHAR(50) NOT NULL,
                    activo TINYINT(1) DEFAULT 1,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    INDEX idx_username (username),
                    INDEX idx_rol (rol)
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
            ''')
            
            # Tabla trabajadores
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS trabajadores (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    rut VARCHAR(50) UNIQUE NOT NULL,
                    nombre VARCHAR(255) NOT NULL,
                    apellido VARCHAR(255) NOT NULL,
                    cargo VARCHAR(100) NOT NULL,
                    telefono VARCHAR(50),
                    email VARCHAR(255),
                    salario DECIMAL(10,2),
                    fecha_contratacion DATE,
                    activo TINYINT(1) DEFAULT 1,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    INDEX idx_rut (rut),
                    INDEX idx_activo (activo)
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
            ''')
            
            # Tabla proveedores
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS proveedores (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    rut VARCHAR(50) UNIQUE NOT NULL,
                    nombre VARCHAR(255) NOT NULL,
                    contacto VARCHAR(255),
                    telefono VARCHAR(50),
                    email VARCHAR(255),
                    direccion TEXT,
                    activo TINYINT(1) DEFAULT 1,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    INDEX idx_rut (rut),
                    INDEX idx_activo (activo)
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
            ''')
            
            # Tabla productos
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS productos (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    codigo VARCHAR(100) UNIQUE NOT NULL,
                    nombre VARCHAR(255) NOT NULL,
                    descripcion TEXT,
                    categoria VARCHAR(100),
                    precio_compra DECIMAL(10,2) NOT NULL,
                    precio_venta DECIMAL(10,2) NOT NULL,
                    stock_actual INT DEFAULT 0,
                    stock_minimo INT DEFAULT 0,
                    activo TINYINT(1) DEFAULT 1,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    INDEX idx_codigo (codigo),
                    INDEX idx_categoria (categoria),
                    INDEX idx_activo (activo)
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
            ''')
            
            # Tabla compras
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS compras (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    proveedor_id INT NOT NULL,
                    usuario_id INT NOT NULL,
                    fecha_compra DATE NOT NULL,
                    total DECIMAL(10,2) NOT NULL,
                    observaciones TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (proveedor_id) REFERENCES proveedores(id),
                    FOREIGN KEY (usuario_id) REFERENCES usuarios(id),
                    INDEX idx_fecha (fecha_compra),
                    INDEX idx_proveedor (proveedor_id)
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
            ''')
            
            # Tabla detalle_compras
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS detalle_compras (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    compra_id INT NOT NULL,
                    producto_id INT NOT NULL,
                    cantidad INT NOT NULL,
                    precio_unitario DECIMAL(10,2) NOT NULL,
                    subtotal DECIMAL(10,2) NOT NULL,
                    FOREIGN KEY (compra_id) REFERENCES compras(id) ON DELETE CASCADE,
                    FOREIGN KEY (producto_id) REFERENCES productos(id),
                    INDEX idx_compra (compra_id),
                    INDEX idx_producto (producto_id)
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
            ''')
            
            # Tabla ventas
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS ventas (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    usuario_id INT NOT NULL,
                    fecha_venta DATE NOT NULL,
                    total DECIMAL(10,2) NOT NULL,
                    metodo_pago VARCHAR(50),
                    observaciones TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (usuario_id) REFERENCES usuarios(id),
                    INDEX idx_fecha (fecha_venta),
                    INDEX idx_usuario (usuario_id)
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
            ''')
            
            # Tabla detalle_ventas
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS detalle_ventas (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    venta_id INT NOT NULL,
                    producto_id INT NOT NULL,
                    cantidad INT NOT NULL,
                    precio_unitario DECIMAL(10,2) NOT NULL,
                    subtotal DECIMAL(10,2) NOT NULL,
                    FOREIGN KEY (venta_id) REFERENCES ventas(id) ON DELETE CASCADE,
                    FOREIGN KEY (producto_id) REFERENCES productos(id),
                    INDEX idx_venta (venta_id),
                    INDEX idx_producto (producto_id)
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
            ''')
            
            conn.close()
            print("✓ Todas las tablas creadas correctamente")
            return True
        except Exception as e:
            print(f"✗ Error al crear tablas: {e}")
            return False
    
    def migrar_datos(self):
        """Migrar datos de SQLite a MySQL"""
        print("\n[3/6] Migrando datos de SQLite a MySQL...")
        
        if not self.sqlite_path.exists():
            print("  ⚠ No existe base de datos SQLite para migrar")
            return True
        
        try:
            # Conectar a ambas bases de datos
            sqlite_conn = sqlite3.connect(str(self.sqlite_path))
            sqlite_conn.row_factory = sqlite3.Row
            mysql_conn = self.conectar_mysql()
            
            tablas_a_migrar = [
                'empresas',
                'usuarios',
                'trabajadores',
                'proveedores',
                'productos',
                'compras',
                'detalle_compras',
                'ventas',
                'detalle_ventas'
            ]
            
            for tabla in tablas_a_migrar:
                try:
                    # Verificar si la tabla existe en SQLite
                    sqlite_cursor = sqlite_conn.cursor()
                    sqlite_cursor.execute(
                        f"SELECT name FROM sqlite_master WHERE type='table' AND name='{tabla}'"
                    )
                    if not sqlite_cursor.fetchone():
                        print(f"  ⊘ Tabla '{tabla}' no existe en SQLite, omitiendo...")
                        continue
                    
                    # Obtener datos de SQLite
                    sqlite_cursor.execute(f"SELECT * FROM {tabla}")
                    registros = sqlite_cursor.fetchall()
                    
                    if not registros:
                        print(f"  ⊘ Tabla '{tabla}': sin datos")
                        continue
                    
                    # Insertar en MySQL
                    mysql_cursor = mysql_conn.cursor()
                    
                    for registro in registros:
                        columnas = registro.keys()
                        # Excluir el ID de autoincremento
                        columnas_sin_id = [col for col in columnas if col != 'id']
                        valores = [registro[col] for col in columnas_sin_id]
                        
                        placeholders = ', '.join(['%s'] * len(valores))
                        columnas_str = ', '.join([f'`{col}`' for col in columnas_sin_id])
                        
                        query = f"INSERT INTO {tabla} ({columnas_str}) VALUES ({placeholders})"
                        mysql_cursor.execute(query, valores)
                    
                    print(f"  ✓ Tabla '{tabla}': {len(registros)} registros migrados")
                    
                except Exception as e:
                    print(f"  ✗ Error migrando tabla '{tabla}': {e}")
            
            sqlite_conn.close()
            mysql_conn.close()
            print("✓ Migración de datos completada")
            return True
            
        except Exception as e:
            print(f"✗ Error en migración de datos: {e}")
            return False
    
    def crear_usuario_admin(self):
        """Crear usuario administrador si no existe"""
        print("\n[4/6] Verificando usuario administrador...")
        try:
            conn = self.conectar_mysql()
            cursor = conn.cursor()
            
            # Verificar si existe el usuario
            cursor.execute(
                "SELECT COUNT(*) as count FROM usuarios WHERE username = %s",
                ('rosaramires90@gmail.com',)
            )
            result = cursor.fetchone()
            
            if result['count'] == 0:
                # Crear usuario admin
                password_hash = security.hash_password('admin123')
                cursor.execute(
                    """INSERT INTO usuarios (username, password_hash, nombre, email, rol, activo)
                       VALUES (%s, %s, %s, %s, %s, %s)""",
                    ('rosaramires90@gmail.com', password_hash, 'Rosa Ramírez', 
                     'rosaramires90@gmail.com', 'admin', 1)
                )
                print("✓ Usuario administrador creado: rosaramires90@gmail.com")
            else:
                print("✓ Usuario administrador ya existe")
            
            conn.close()
            return True
        except Exception as e:
            print(f"✗ Error al crear usuario administrador: {e}")
            return False
    
    def configurar_variables_entorno(self):
        """Configurar variables de entorno para usar MySQL"""
        print("\n[5/6] Configurando variables de entorno...")
        
        env_content = f"""# Configuración de Base de Datos MySQL
# Generado automáticamente: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

APP_DB_TYPE=mysql
APP_DB_HOST={self.mysql_config['host']}
APP_DB_PORT={self.mysql_config['port']}
APP_DB_USER={self.mysql_config['user']}
APP_DB_PASSWORD={self.mysql_config['password']}
APP_DB_NAME={self.mysql_config['database']}
"""
        
        env_file = Path(__file__).parent.parent / '.env'
        
        try:
            with open(env_file, 'w', encoding='utf-8') as f:
                f.write(env_content)
            print(f"✓ Archivo .env creado en: {env_file}")
            return True
        except Exception as e:
            print(f"✗ Error al crear archivo .env: {e}")
            return False
    
    def verificar_instalacion(self):
        """Verificar que la instalación fue exitosa"""
        print("\n[6/6] Verificando instalación...")
        try:
            conn = self.conectar_mysql()
            cursor = conn.cursor()
            
            # Contar usuarios
            cursor.execute("SELECT COUNT(*) as count FROM usuarios")
            usuarios = cursor.fetchone()['count']
            
            # Contar productos
            cursor.execute("SELECT COUNT(*) as count FROM productos")
            productos = cursor.fetchone()['count']
            
            conn.close()
            
            print(f"✓ Base de datos operativa")
            print(f"  - Usuarios: {usuarios}")
            print(f"  - Productos: {productos}")
            return True
            
        except Exception as e:
            print(f"✗ Error en verificación: {e}")
            return False
    
    def ejecutar_migracion(self):
        """Ejecutar todo el proceso de migración"""
        print("=" * 70)
        print(" MIGRACIÓN PROFESIONAL DE SQLITE A MYSQL")
        print("=" * 70)
        print(f"\nConexión MySQL:")
        print(f"  Host: {self.mysql_config['host']}:{self.mysql_config['port']}")
        print(f"  Usuario: {self.mysql_config['user']}")
        print(f"  Base de datos: {self.mysql_config['database']}")
        
        # Ejecutar pasos de migración
        if not self.crear_base_datos():
            return False
        
        if not self.crear_tablas_mysql():
            return False
        
        if not self.migrar_datos():
            return False
        
        if not self.crear_usuario_admin():
            return False
        
        if not self.configurar_variables_entorno():
            return False
        
        if not self.verificar_instalacion():
            return False
        
        print("\n" + "=" * 70)
        print(" ✓ MIGRACIÓN COMPLETADA EXITOSAMENTE")
        print("=" * 70)
        print("\nCredenciales de acceso:")
        print("  Usuario: rosaramires90@gmail.com")
        print("  Contraseña: admin123")
        print("\nPróximos pasos:")
        print("  1. Reinicia la aplicación: python main.py")
        print("  2. El sistema ahora usará MySQL automáticamente")
        print("=" * 70)
        return True


def main():
    """Función principal"""
    try:
        # Verificar PyMySQL
        try:
            import pymysql
        except ImportError:
            print("Error: PyMySQL no está instalado")
            print("Instala con: pip install pymysql")
            sys.exit(1)
        
        # Ejecutar migración
        migracion = MigracionMySQL()
        if migracion.ejecutar_migracion():
            sys.exit(0)
        else:
            print("\n✗ La migración falló. Revisa los errores anteriores.")
            sys.exit(1)
            
    except KeyboardInterrupt:
        print("\n\n✗ Migración cancelada por el usuario")
        sys.exit(1)
    except Exception as e:
        print(f"\n✗ Error inesperado: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()
