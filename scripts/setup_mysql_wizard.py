"""
Script de configuración y migración a MySQL - Guía paso a paso
Ejecutar desde la raíz del proyecto
"""
import os
import sys
from pathlib import Path

# Cargar dotenv antes de cualquier otra cosa
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    print("Instalando python-dotenv...")
    os.system("pip install python-dotenv")
    from dotenv import load_dotenv
    load_dotenv()

def verificar_pymysql():
    """Verificar que PyMySQL esté instalado"""
    try:
        import pymysql
        return True
    except ImportError:
        print("\n[ERROR] PyMySQL no está instalado")
        print("Instalando PyMySQL...")
        os.system("pip install pymysql")
        try:
            import pymysql
            return True
        except:
            return False

def verificar_mysql_workbench():
    """Verificar que MySQL esté corriendo"""
    print("\n" + "="*70)
    print(" VERIFICACIÓN DE MYSQL")
    print("="*70)
    print("\n¿Tienes MySQL Workbench abierto? (Sí/No)")
    print("NOTA: MySQL Workbench debe estar ejecutándose en el puerto 3306")
    respuesta = input("\n> ").strip().lower()
    
    if respuesta in ['si', 'sí', 's', 'yes', 'y']:
        return True
    else:
        print("\n[ACCIÓN REQUERIDA]")
        print("1. Abre MySQL Workbench")
        print("2. Conecta a tu servidor local (localhost:3306)")
        print("3. Ejecuta este script nuevamente")
        return False

def configurar_credenciales():
    """Configurar credenciales de MySQL"""
    print("\n" + "="*70)
    print(" CONFIGURACIÓN DE CREDENCIALES MYSQL")
    print("="*70)
    
    print("\nIngresa las credenciales de MySQL Workbench:")
    print("(Presiona Enter para usar valores por defecto)")
    
    host = input("\nHost [localhost]: ").strip() or "localhost"
    port = input("Puerto [3306]: ").strip() or "3306"
    user = input("Usuario [root]: ").strip() or "root"
    
    print("\n[IMPORTANTE] Ingresa la contraseña de MySQL:")
    password = input("Contraseña: ").strip()
    
    if not password:
        print("\n[ADVERTENCIA] La contraseña está vacía.")
        print("Si tu MySQL tiene contraseña, debes ingresarla.")
        confirmar = input("¿Continuar sin contraseña? (si/no): ").strip().lower()
        if confirmar not in ['si', 'sí', 's', 'yes', 'y']:
            return None
    
    database = input("\nNombre de la base de datos [donarosa]: ").strip() or "donarosa"
    
    config = {
        'host': host,
        'port': port,
        'user': user,
        'password': password,
        'database': database
    }
    
    return config

def probar_conexion(config):
    """Probar conexión a MySQL"""
    print("\n" + "="*70)
    print(" PROBANDO CONEXIÓN A MYSQL")
    print("="*70)
    
    try:
        import pymysql
        print(f"\nConectando a {config['host']}:{config['port']} como {config['user']}...")
        
        conn = pymysql.connect(
            host=config['host'],
            port=int(config['port']),
            user=config['user'],
            password=config['password'],
            autocommit=True
        )
        
        cursor = conn.cursor()
        cursor.execute("SELECT VERSION()")
        version = cursor.fetchone()
        conn.close()
        
        print(f"✓ Conexión exitosa a MySQL {version[0]}")
        return True
        
    except Exception as e:
        print(f"\n✗ Error de conexión: {e}")
        print("\nPosibles soluciones:")
        print("1. Verifica que MySQL Workbench esté ejecutándose")
        print("2. Verifica que las credenciales sean correctas")
        print("3. Verifica que el puerto 3306 esté libre")
        return False

def guardar_configuracion(config):
    """Guardar configuración en .env"""
    print("\n" + "="*70)
    print(" GUARDANDO CONFIGURACIÓN")
    print("="*70)
    
    env_content = f"""# Configuración de Base de Datos MySQL
# Generado automáticamente

APP_DB_TYPE=mysql
APP_DB_HOST={config['host']}
APP_DB_PORT={config['port']}
APP_DB_USER={config['user']}
APP_DB_PASSWORD={config['password']}
APP_DB_NAME={config['database']}
"""
    
    env_file = Path(__file__).parent.parent / '.env'
    
    try:
        with open(env_file, 'w', encoding='utf-8') as f:
            f.write(env_content)
        print(f"✓ Configuración guardada en: {env_file}")
        return True
    except Exception as e:
        print(f"✗ Error al guardar configuración: {e}")
        return False

def ejecutar_migracion():
    """Ejecutar script de migración"""
    print("\n" + "="*70)
    print(" EJECUTANDO MIGRACIÓN")
    print("="*70)
    
    script_migracion = Path(__file__).parent / 'migrate_to_mysql_complete.py'
    
    if not script_migracion.exists():
        print(f"✗ Script de migración no encontrado: {script_migracion}")
        return False
    
    print("\nIniciando migración...")
    resultado = os.system(f'python "{script_migracion}"')
    
    return resultado == 0

def main():
    """Función principal"""
    print("\n" + "="*70)
    print(" ASISTENTE DE MIGRACIÓN A MYSQL")
    print(" Sistema Integral de Gestión Comercial - Doña Rosa")
    print("="*70)
    
    # Paso 1: Verificar PyMySQL
    if not verificar_pymysql():
        print("\n✗ No se pudo instalar PyMySQL")
        return
    
    # Paso 2: Verificar MySQL Workbench
    if not verificar_mysql_workbench():
        return
    
    # Paso 3: Configurar credenciales
    config = configurar_credenciales()
    if not config:
        print("\n✗ Configuración cancelada")
        return
    
    # Paso 4: Probar conexión
    if not probar_conexion(config):
        print("\n✗ No se pudo conectar a MySQL")
        retry = input("\n¿Intentar nuevamente? (si/no): ").strip().lower()
        if retry in ['si', 'sí', 's', 'yes', 'y']:
            main()
        return
    
    # Paso 5: Guardar configuración
    if not guardar_configuracion(config):
        print("\n✗ No se pudo guardar la configuración")
        return
    
    # Paso 6: Confirmar migración
    print("\n" + "="*70)
    print(" LISTO PARA MIGRAR")
    print("="*70)
    print("\nSe realizarán las siguientes acciones:")
    print("  1. Crear base de datos 'donarosa' en MySQL")
    print("  2. Crear todas las tablas necesarias")
    print("  3. Migrar datos existentes (si hay)")
    print("  4. Crear usuario administrador:")
    print("     - Usuario: rosaramires90@gmail.com")
    print("     - Contraseña: admin123")
    
    confirmar = input("\n¿Continuar con la migración? (si/no): ").strip().lower()
    
    if confirmar not in ['si', 'sí', 's', 'yes', 'y']:
        print("\n✗ Migración cancelada")
        return
    
    # Paso 7: Ejecutar migración
    if ejecutar_migracion():
        print("\n" + "="*70)
        print(" ✓ MIGRACIÓN COMPLETADA EXITOSAMENTE")
        print("="*70)
        print("\n¡Tu sistema ahora está configurado para usar MySQL!")
        print("\nPróximos pasos:")
        print("  1. Ejecuta: python main.py")
        print("  2. Ingresa con: rosaramires90@gmail.com / admin123")
        print("="*70)
    else:
        print("\n✗ La migración falló. Revisa los errores anteriores.")

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n✗ Proceso cancelado por el usuario")
    except Exception as e:
        print(f"\n✗ Error inesperado: {e}")
        import traceback
        traceback.print_exc()
