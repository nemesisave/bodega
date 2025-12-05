from config.database import db
from core.security import security
from core.logger import logger
from datetime import datetime, date

class SeedData:
    """Clase para cargar datos iniciales en la base de datos"""
    
    @staticmethod
    def cargar_datos_iniciales():
        """Cargar todos los datos iniciales"""
        try:
            # Verificar si ya existen datos
            if SeedData._existen_datos():
                logger.info("Ya existen datos en la base de datos, omitiendo carga inicial")
                return
            
            logger.info("Cargando datos iniciales...")
            
            # Cargar datos en orden
            SeedData._cargar_empresa()
            SeedData._cargar_usuarios()
            SeedData._cargar_proveedores()
            SeedData._cargar_trabajadores()
            SeedData._cargar_productos()
            
            logger.info("Datos iniciales cargados exitosamente")
            
        except Exception as e:
            logger.error(f"Error cargando datos iniciales: {e}")
            raise
    
    @staticmethod
    def _existen_datos() -> bool:
        """Verificar si ya existen datos en la base de datos"""
        try:
            # Verificar si existe la empresa
            query = "SELECT COUNT(*) as count FROM empresas"
            result = db.execute_query(query)
            return result[0]['count'] > 0 if result else False
        except Exception:
            return False
    
    @staticmethod
    def _cargar_empresa():
        """Cargar datos de la empresa"""
        query = """
            INSERT INTO empresas (nombre, rut, direccion, telefono, email)
            VALUES (?, ?, ?, ?, ?)
        """
        params = (
            "Bodega Doña Rosa",
            "76234567-8",
            "Av. Principal 123, Santiago",
            "+56 2 2345 6789",
            "contacto@bodegadonarosa.cl"
        )
        db.execute_query(query, params)
        logger.info("Datos de empresa cargados")
    
    @staticmethod
    def _cargar_usuarios():
        """Cargar usuario administrador inicial"""
        # Solo crear el usuario administrador (Rosa Ramírez)
        usuario_data = {
            'username': 'rosaramires90@gmail.com',
            'password': 'admin123',
            'nombre': 'Rosa Ramírez',
            'email': 'rosaramires90@gmail.com',
            'rol': 'admin'
        }
        
        password_hash = security.hash_password(usuario_data['password'])
        query = """
            INSERT INTO usuarios (username, password_hash, nombre, email, rol)
            VALUES (?, ?, ?, ?, ?)
        """
        params = (
            usuario_data['username'],
            password_hash,
            usuario_data['nombre'],
            usuario_data['email'],
            usuario_data['rol']
        )
        db.execute_query(query, params)
        
        logger.info("Usuario administrador inicial cargado")
    
    @staticmethod
    def _cargar_proveedores():
        """Cargar proveedores iniciales"""
        proveedores = [
            {
                'nombre': 'Distribuidora Alimentos S.A.',
                'rut': '12345678-9',
                'direccion': 'Av. Industrial 456, Santiago',
                'telefono': '+56 2 2456 7890',
                'email': 'ventas@dalimentos.cl',
                'producto_principal': 'Abarrotes'
            },
            {
                'nombre': 'Lácteos Frescos Ltda.',
                'rut': '23456789-0',
                'direccion': 'Camino La lechera 789, Rancagua',
                'telefono': '+56 72 2789 0123',
                'email': 'pedidos@lacteosfrescos.cl',
                'producto_principal': 'Lácteos'
            },
            {
                'nombre': 'Bebidas Nacionales S.A.',
                'rut': '34567890-1',
                'direccion': 'Av. del Vino 321, Curicó',
                'telefono': '+56 75 2901 2345',
                'email': 'contacto@bebidasnacionales.cl',
                'producto_principal': 'Bebidas'
            }
        ]
        
        for proveedor_data in proveedores:
            query = """
                INSERT INTO proveedores (nombre, rut, direccion, telefono, email, producto_principal)
                VALUES (?, ?, ?, ?, ?, ?)
            """
            params = (
                proveedor_data['nombre'],
                proveedor_data['rut'],
                proveedor_data['direccion'],
                proveedor_data['telefono'],
                proveedor_data['email'],
                proveedor_data['producto_principal']
            )
            db.execute_query(query, params)
        
        logger.info("Proveedores iniciales cargados")
    
    @staticmethod
    def _cargar_trabajadores():
        """No crear trabajadores iniciales: serán ingresados por el administrador."""
        logger.info("Sin trabajadores iniciales: el administrador los registrará manualmente")
    
    @staticmethod
    def _cargar_productos():
        """Cargar productos iniciales"""
        productos = [
            {
                'codigo': 'ARROZ-001',
                'nombre': 'Arroz Grado 1',
                'descripcion': 'Arroz grano largo 1kg',
                'categoria': 'Abarrotes',
                'precio_compra': 800,
                'precio_venta': 1200,
                'stock_actual': 50,
                'stock_minimo': 10,
                'stock_maximo': 100,
                'proveedor_id': 1
            },
            {
                'codigo': 'LECHE-001',
                'nombre': 'Leche Entera',
                'descripcion': 'Leche entera 1L',
                'categoria': 'Lácteos',
                'precio_compra': 600,
                'precio_venta': 850,
                'stock_actual': 30,
                'stock_minimo': 15,
                'stock_maximo': 80,
                'proveedor_id': 2
            },
            {
                'codigo': 'AZUCAR-001',
                'nombre': 'Azúcar Rubia',
                'descripcion': 'Azúcar rubia 1kg',
                'categoria': 'Abarrotes',
                'precio_compra': 700,
                'precio_venta': 950,
                'stock_actual': 40,
                'stock_minimo': 8,
                'stock_maximo': 60,
                'proveedor_id': 1
            },
            {
                'codigo': 'ACEITE-001',
                'nombre': 'Aceite Vegetal',
                'descripcion': 'Aceite vegetal 1L',
                'categoria': 'Abarrotes',
                'precio_compra': 1200,
                'precio_venta': 1800,
                'stock_actual': 25,
                'stock_minimo': 5,
                'stock_maximo': 40,
                'proveedor_id': 1
            },
            {
                'codigo': 'COCA-001',
                'nombre': 'Coca-Cola',
                'descripcion': 'Coca-Cola 1.5L',
                'categoria': 'Bebidas',
                'precio_compra': 800,
                'precio_venta': 1200,
                'stock_actual': 35,
                'stock_minimo': 12,
                'stock_maximo': 50,
                'proveedor_id': 3
            }
        ]
        
        for producto_data in productos:
            query = """
                INSERT INTO productos 
                (codigo, nombre, descripcion, categoria, precio_compra, precio_venta,
                 stock_actual, stock_minimo, stock_maximo, proveedor_id)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """
            params = (
                producto_data['codigo'],
                producto_data['nombre'],
                producto_data['descripcion'],
                producto_data['categoria'],
                producto_data['precio_compra'],
                producto_data['precio_venta'],
                producto_data['stock_actual'],
                producto_data['stock_minimo'],
                producto_data['stock_maximo'],
                producto_data['proveedor_id']
            )
            db.execute_query(query, params)
        
        logger.info("Productos iniciales cargados")

# Ejecutar carga de datos si se ejecuta directamente
if __name__ == "__main__":
    SeedData.cargar_datos_iniciales()