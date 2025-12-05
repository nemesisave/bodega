import sqlite3
from pathlib import Path
from .environment import env
from core.logger import logger

# Intentar importar driver MySQL (PyMySQL). Si no está disponible, seguiremos usando sqlite.
try:
    import pymysql
    from pymysql.cursors import DictCursor
    _HAS_PYMYSQL = True
except Exception:
    pymysql = None
    DictCursor = None
    _HAS_PYMYSQL = False

class Database:
    """Manejador de base de datos SQLite"""
    
    def __init__(self):
        self._create_database()
    
    def _create_database(self):
        """Crear la base de datos y directorios necesarios"""
        try:
            # Crear directorios si no existen
            env.logs_path.mkdir(parents=True, exist_ok=True)
            env.backups_path.mkdir(parents=True, exist_ok=True)
            env.database_path.parent.mkdir(parents=True, exist_ok=True)
            # Soporte para MySQL vía variables de entorno
            if env.database_type == 'mysql' and _HAS_PYMYSQL:
                # Intentar conectar al servidor MySQL y crear la base de datos si no existe
                logger.info("Usando MySQL como backend de datos")
                conn = pymysql.connect(host=env.mysql_host, port=env.mysql_port,
                                       user=env.mysql_user, password=env.mysql_password,
                                       cursorclass=DictCursor, autocommit=True)
                try:
                    cur = conn.cursor()
                    cur.execute(f"CREATE DATABASE IF NOT EXISTS `{env.mysql_database}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;")
                    logger.info(f"Verificando base de datos MySQL: {env.mysql_database}")
                finally:
                    conn.close()
                # Crear tablas si es necesario (no tenemos un archivo .db para comprobar)
                self._create_tables()
            else:
                # SQLite por defecto
                if not env.database_path.exists():
                    logger.info("Creando nueva base de datos SQLite...")
                    self._create_tables()
                else:
                    logger.info("Base de datos SQLite encontrada")
                
        except Exception as e:
            logger.error(f"Error al crear base de datos: {e}")
            raise
    
    def _create_tables(self):
        """Crear las tablas iniciales"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            # Determinar si estamos usando MySQL
            is_mysql = env.database_type == 'mysql' and _HAS_PYMYSQL
            
            if is_mysql:
                # SQL para MySQL
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS empresas (
                        id INT AUTO_INCREMENT PRIMARY KEY,
                        nombre VARCHAR(255) NOT NULL,
                        rut VARCHAR(50) UNIQUE NOT NULL,
                        direccion TEXT,
                        telefono VARCHAR(50),
                        email VARCHAR(255),
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
                ''')
                
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS usuarios (
                        id INT AUTO_INCREMENT PRIMARY KEY,
                        username VARCHAR(150) UNIQUE NOT NULL,
                        password_hash VARCHAR(255) NOT NULL,
                        nombre VARCHAR(255) NOT NULL,
                        email VARCHAR(255),
                        rol VARCHAR(50) NOT NULL,
                        activo TINYINT(1) DEFAULT 1,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
                ''')
                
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
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
                ''')
                
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS proveedores (
                        id INT AUTO_INCREMENT PRIMARY KEY,
                        rut VARCHAR(50) UNIQUE NOT NULL,
                        nombre VARCHAR(255) NOT NULL,
                        contacto VARCHAR(255),
                        telefono VARCHAR(50),
                        email VARCHAR(255),
                        direccion TEXT,
                        producto_principal VARCHAR(255),
                        activo TINYINT(1) DEFAULT 1,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
                ''')
                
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
                        stock_minimo INT DEFAULT 10,
                        stock_maximo INT DEFAULT 100,
                        proveedor_id INT NULL,
                        activo TINYINT(1) DEFAULT 1,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        FOREIGN KEY (proveedor_id) REFERENCES proveedores(id)
                    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
                ''')
                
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
                        FOREIGN KEY (usuario_id) REFERENCES usuarios(id)
                    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
                ''')
                
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS detalle_compras (
                        id INT AUTO_INCREMENT PRIMARY KEY,
                        compra_id INT NOT NULL,
                        producto_id INT NOT NULL,
                        cantidad INT NOT NULL,
                        precio_unitario DECIMAL(10,2) NOT NULL,
                        subtotal DECIMAL(10,2) NOT NULL,
                        FOREIGN KEY (compra_id) REFERENCES compras(id) ON DELETE CASCADE,
                        FOREIGN KEY (producto_id) REFERENCES productos(id)
                    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
                ''')
                
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS ventas (
                        id INT AUTO_INCREMENT PRIMARY KEY,
                        numero_boleta VARCHAR(100) UNIQUE,
                        fecha DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                        cliente_nombre VARCHAR(255),
                        cliente_rut VARCHAR(50),
                        subtotal DECIMAL(10,2) NOT NULL DEFAULT 0,
                        iva DECIMAL(10,2) NOT NULL DEFAULT 0,
                        total DECIMAL(10,2) NOT NULL DEFAULT 0,
                        usuario_id INT NOT NULL,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        FOREIGN KEY (usuario_id) REFERENCES usuarios(id)
                    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
                ''')
                
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS detalle_ventas (
                        id INT AUTO_INCREMENT PRIMARY KEY,
                        venta_id INT NOT NULL,
                        producto_id INT NOT NULL,
                        cantidad INT NOT NULL,
                        precio_unitario DECIMAL(10,2) NOT NULL,
                        total_linea DECIMAL(10,2) NOT NULL,
                        FOREIGN KEY (venta_id) REFERENCES ventas(id) ON DELETE CASCADE,
                        FOREIGN KEY (producto_id) REFERENCES productos(id)
                    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
                ''')

                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS inventario_movimientos (
                        id INT AUTO_INCREMENT PRIMARY KEY,
                        producto_id INT NOT NULL,
                        tipo VARCHAR(50) NOT NULL,
                        cantidad INT NOT NULL,
                        cantidad_anterior INT NOT NULL,
                        cantidad_nueva INT NOT NULL,
                        motivo TEXT,
                        referencia_id INT,
                        referencia_tipo VARCHAR(50),
                        usuario_id INT NOT NULL,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        FOREIGN KEY (producto_id) REFERENCES productos(id),
                        FOREIGN KEY (usuario_id) REFERENCES usuarios(id)
                    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
                ''')
                
            else:
                # SQL para SQLite (original)
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS empresas (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        nombre TEXT NOT NULL,
                        rut TEXT UNIQUE NOT NULL,
                        direccion TEXT,
                        telefono TEXT,
                        email TEXT,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                ''')
                
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS usuarios (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        username TEXT UNIQUE NOT NULL,
                        password_hash TEXT NOT NULL,
                        nombre TEXT NOT NULL,
                        email TEXT,
                        rol TEXT NOT NULL,
                        activo BOOLEAN DEFAULT 1,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                ''')
                
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS trabajadores (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        rut TEXT UNIQUE NOT NULL,
                        nombre TEXT NOT NULL,
                        apellido TEXT NOT NULL,
                        cargo TEXT NOT NULL,
                        telefono TEXT,
                        email TEXT,
                        salario REAL,
                        fecha_contratacion DATE,
                        activo BOOLEAN DEFAULT 1,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                ''')
                
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS proveedores (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        nombre TEXT NOT NULL,
                        rut TEXT UNIQUE NOT NULL,
                        direccion TEXT,
                        telefono TEXT,
                        email TEXT,
                        producto_principal TEXT,
                        activo BOOLEAN DEFAULT 1,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                ''')
                
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS productos (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        codigo TEXT UNIQUE NOT NULL,
                        nombre TEXT NOT NULL,
                        descripcion TEXT,
                        categoria TEXT NOT NULL,
                        precio_compra REAL NOT NULL,
                        precio_venta REAL NOT NULL,
                        stock_actual INTEGER DEFAULT 0,
                        stock_minimo INTEGER DEFAULT 10,
                        stock_maximo INTEGER DEFAULT 100,
                        proveedor_id INTEGER,
                        activo BOOLEAN DEFAULT 1,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        FOREIGN KEY (proveedor_id) REFERENCES proveedores (id)
                    )
                ''')
                
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS ventas (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        numero_boleta TEXT UNIQUE NOT NULL,
                        fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        cliente_nombre TEXT,
                        cliente_rut TEXT,
                        subtotal REAL NOT NULL,
                        iva REAL NOT NULL,
                        total REAL NOT NULL,
                        usuario_id INTEGER NOT NULL,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        FOREIGN KEY (usuario_id) REFERENCES usuarios (id)
                    )
                ''')
                
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS detalle_ventas (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        venta_id INTEGER NOT NULL,
                        producto_id INTEGER NOT NULL,
                        cantidad INTEGER NOT NULL,
                        precio_unitario REAL NOT NULL,
                        total_linea REAL NOT NULL,
                        FOREIGN KEY (venta_id) REFERENCES ventas (id),
                        FOREIGN KEY (producto_id) REFERENCES productos (id)
                    )
                ''')
                
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS compras (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        numero_factura TEXT UNIQUE NOT NULL,
                        fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        proveedor_id INTEGER NOT NULL,
                        subtotal REAL NOT NULL,
                        iva REAL NOT NULL,
                        total REAL NOT NULL,
                        usuario_id INTEGER NOT NULL,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        FOREIGN KEY (proveedor_id) REFERENCES proveedores (id),
                        FOREIGN KEY (usuario_id) REFERENCES usuarios (id)
                    )
                ''')
                
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS detalle_compras (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        compra_id INTEGER NOT NULL,
                        producto_id INTEGER NOT NULL,
                        cantidad INTEGER NOT NULL,
                        precio_unitario REAL NOT NULL,
                        total_linea REAL NOT NULL,
                        FOREIGN KEY (compra_id) REFERENCES compras (id),
                        FOREIGN KEY (producto_id) REFERENCES productos (id)
                    )
                ''')
                
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS inventario_movimientos (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        producto_id INTEGER NOT NULL,
                        tipo TEXT NOT NULL,
                        cantidad INTEGER NOT NULL,
                        cantidad_anterior INTEGER NOT NULL,
                        cantidad_nueva INTEGER NOT NULL,
                        motivo TEXT,
                        referencia_id INTEGER,
                        referencia_tipo TEXT,
                        usuario_id INTEGER NOT NULL,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        FOREIGN KEY (producto_id) REFERENCES productos (id),
                        FOREIGN KEY (usuario_id) REFERENCES usuarios (id)
                    )
                ''')
            
            if is_mysql:
                self._sync_mysql_schema(cursor)

            # Para MySQL commit lo maneja el cursor/connection según autocommit
            try:
                conn.commit()
            except Exception:
                pass
            conn.close()
            logger.info("Tablas creadas exitosamente")
            
        except Exception as e:
            logger.error(f"Error al crear tablas: {e}")
            raise

    def _sync_mysql_schema(self, cursor):
        """Alinear columnas críticas cuando se usa MySQL."""
        if env.database_type != 'mysql' or not _HAS_PYMYSQL:
            return

        def column_exists(table, column):
            cursor.execute(f"SHOW COLUMNS FROM `{table}` LIKE %s", (column,))
            return cursor.fetchone() is not None

        def add_column(table, column_ddl):
            cursor.execute(f"ALTER TABLE `{table}` ADD COLUMN {column_ddl}")

        def rename_column(table, old, new, column_ddl):
            cursor.execute(f"ALTER TABLE `{table}` CHANGE COLUMN `{old}` `{new}` {column_ddl}")

        # Alinear tabla ventas
        if column_exists('ventas', 'fecha_venta') and not column_exists('ventas', 'fecha'):
            rename_column('ventas', 'fecha_venta', 'fecha', 'DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP')

        required_columns = {
            'numero_boleta': "`numero_boleta` VARCHAR(100) NULL",
            'cliente_nombre': "`cliente_nombre` VARCHAR(255) NULL",
            'cliente_rut': "`cliente_rut` VARCHAR(50) NULL",
            'subtotal': "`subtotal` DECIMAL(10,2) NOT NULL DEFAULT 0",
            'iva': "`iva` DECIMAL(10,2) NOT NULL DEFAULT 0"
        }

        for ddl in required_columns.values():
            column_name = ddl.split('`')[1]
            if not column_exists('ventas', column_name):
                add_column('ventas', ddl)

        # Alinear detalle_ventas
        if column_exists('detalle_ventas', 'subtotal') and not column_exists('detalle_ventas', 'total_linea'):
            rename_column('detalle_ventas', 'subtotal', 'total_linea', 'DECIMAL(10,2) NOT NULL DEFAULT 0')
        elif not column_exists('detalle_ventas', 'total_linea'):
            add_column('detalle_ventas', '`total_linea` DECIMAL(10,2) NOT NULL DEFAULT 0')

        # Alinear productos con columnas usadas en la app
        producto_columns = {
            'stock_minimo': '`stock_minimo` INT DEFAULT 10',
            'stock_maximo': '`stock_maximo` INT DEFAULT 100',
            'proveedor_id': '`proveedor_id` INT NULL'
        }

        for column, ddl in producto_columns.items():
            if not column_exists('productos', column):
                add_column('productos', ddl)

        if not column_exists('proveedores', 'producto_principal'):
            add_column('proveedores', '`producto_principal` VARCHAR(255) NULL')
    
    def get_connection(self):
        """Obtener conexión a la base de datos"""
        try:
            if env.database_type == 'mysql' and _HAS_PYMYSQL:
                # Conectar a la base de datos MySQL y devolver connection con DictCursor
                conn = pymysql.connect(host=env.mysql_host,
                                       port=env.mysql_port,
                                       user=env.mysql_user,
                                       password=env.mysql_password,
                                       database=env.mysql_database,
                                       cursorclass=DictCursor,
                                       autocommit=False)
                return conn
            else:
                conn = sqlite3.connect(env.database_path)
                conn.row_factory = sqlite3.Row
                return conn
        except Exception as e:
            logger.error(f"Error al conectar a la base de datos: {e}")
            raise
    
    def execute_query(self, query, params=()):
        """Ejecutar consulta y retornar resultados"""
        conn = None
        cursor = None
        try:
            conn = self.get_connection()
            cursor = conn.cursor()

            use_mysql = env.database_type == 'mysql' and _HAS_PYMYSQL
            final_query = self._adapt_query_placeholders(query, use_mysql)

            cursor.execute(final_query, params)

            if final_query.strip().upper().startswith('SELECT'):
                # En MySQL con DictCursor obtenemos dicts; en sqlite Row -> sqlite.Row
                rows = cursor.fetchall()
                # Normalizar a lista de dicts
                if isinstance(rows, list):
                    result = [dict(r) if not isinstance(r, dict) else r for r in rows]
                else:
                    result = rows
            else:
                conn.commit()
                try:
                    result = cursor.lastrowid
                except Exception:
                    result = None

            return result
            
        except Exception as e:
            if conn:
                try:
                    conn.rollback()
                except Exception:
                    pass
            logger.error(f"Error en consulta: {e}")
            raise
        finally:
            if cursor:
                try:
                    cursor.close()
                except Exception:
                    pass
            if conn:
                try:
                    conn.close()
                except Exception:
                    pass

    def _adapt_query_placeholders(self, query: str, use_mysql: bool) -> str:
        """Normalizar placeholders para compatibilidad entre SQLite y MySQL."""
        normalized_query = query
        if use_mysql:
            if '?' in normalized_query:
                normalized_query = normalized_query.replace('?', '%s')
            return normalized_query

        if '%s' in normalized_query:
            normalized_query = normalized_query.replace('%s', '?')
        return normalized_query

    def adapt_query(self, query: str) -> str:
        """Exponer la adaptación de placeholders para uso externo."""
        use_mysql = env.database_type == 'mysql' and _HAS_PYMYSQL
        return self._adapt_query_placeholders(query, use_mysql)

# Instancia global de base de datos
db = Database()