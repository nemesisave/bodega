"""
Script de verificación del sistema - Doña Rosa
Verifica que todas las dependencias y configuraciones estén correctas
"""

import sys
import os
from pathlib import Path

# Colores para terminal
class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    END = '\033[0m'
    BOLD = '\033[1m'

def print_section(title):
    print(f"\n{Colors.BOLD}{Colors.BLUE}{'='*60}{Colors.END}")
    print(f"{Colors.BOLD}{Colors.BLUE}{title:^60}{Colors.END}")
    print(f"{Colors.BOLD}{Colors.BLUE}{'='*60}{Colors.END}\n")

def print_success(message):
    print(f"{Colors.GREEN}✓{Colors.END} {message}")

def print_error(message):
    print(f"{Colors.RED}✗{Colors.END} {message}")

def print_warning(message):
    print(f"{Colors.YELLOW}⚠{Colors.END} {message}")

def print_info(message):
    print(f"{Colors.BLUE}ℹ{Colors.END} {message}")

def check_python_version():
    """Verificar versión de Python"""
    print_section("VERIFICACIÓN DE PYTHON")
    
    version = sys.version_info
    version_str = f"{version.major}.{version.minor}.{version.micro}"
    
    print(f"Versión de Python: {version_str}")
    
    if version.major == 3 and version.minor >= 8:
        print_success("Versión de Python compatible")
        return True
    else:
        print_error(f"Se requiere Python 3.8 o superior (actual: {version_str})")
        return False

def check_dependencies():
    """Verificar dependencias instaladas"""
    print_section("VERIFICACIÓN DE DEPENDENCIAS")
    
    dependencies = {
        'tkinter': 'Interfaz gráfica',
        'PIL': 'Procesamiento de imágenes (Pillow)',
        'pymysql': 'Conector MySQL',
        'bcrypt': 'Hashing de contraseñas',
        'matplotlib': 'Gráficos y reportes',
        'dotenv': 'Variables de entorno (python-dotenv)'
    }
    
    all_ok = True
    
    for module, description in dependencies.items():
        try:
            if module == 'dotenv':
                __import__('dotenv')
            else:
                __import__(module)
            print_success(f"{description}")
        except ImportError:
            print_error(f"{description} - NO INSTALADO")
            all_ok = False
    
    if not all_ok:
        print_warning("\nAlgunas dependencias no están instaladas.")
        print_info("Ejecute: pip install -r requirements.txt")
    
    return all_ok

def check_directories():
    """Verificar estructura de directorios"""
    print_section("VERIFICACIÓN DE DIRECTORIOS")
    
    base_dir = Path(__file__).parent.parent
    
    required_dirs = [
        'assets',
        'assets/icons',
        'assets/images',
        'config',
        'core',
        'data',
        'data/logs',
        'data/backups',
        'models',
        'modules',
        'services',
        'ui',
        'scripts'
    ]
    
    all_ok = True
    
    for dir_path in required_dirs:
        full_path = base_dir / dir_path
        if full_path.exists():
            print_success(f"{dir_path}/")
        else:
            print_warning(f"{dir_path}/ - NO EXISTE (se creará automáticamente)")
    
    return all_ok

def check_database():
    """Verificar configuración de base de datos"""
    print_section("VERIFICACIÓN DE BASE DE DATOS")
    
    base_dir = Path(__file__).parent.parent
    db_path = base_dir / 'data' / 'bodega.db'
    env_file = base_dir / '.env'
    
    # Verificar si existe .env
    if env_file.exists():
        print_success("Archivo .env encontrado")
        
        # Intentar leer configuración
        try:
            with open(env_file, 'r') as f:
                content = f.read()
                if 'APP_DB_TYPE=mysql' in content:
                    print_info("Configurado para usar MySQL")
                    
                    # Verificar que PyMySQL esté instalado
                    try:
                        import pymysql
                        print_success("PyMySQL instalado")
                        
                        # Intentar extraer configuración
                        for line in content.split('\n'):
                            if line.startswith('APP_DB_'):
                                print_info(f"  {line}")
                    except ImportError:
                        print_error("PyMySQL no está instalado")
                        print_info("Ejecute: pip install PyMySQL")
                else:
                    print_info("Configurado para usar SQLite (por defecto)")
        except Exception as e:
            print_warning(f"No se pudo leer .env: {e}")
    else:
        print_info("No hay archivo .env (se usará SQLite por defecto)")
        print_info("Para usar MySQL, copie .env.example a .env y configure")
    
    # Verificar SQLite
    if db_path.exists():
        print_success(f"Base de datos SQLite encontrada: {db_path.name}")
        size = db_path.stat().st_size / 1024  # KB
        print_info(f"  Tamaño: {size:.2f} KB")
    else:
        print_info("Base de datos SQLite no existe (se creará al iniciar)")
    
    return True

def check_mysql_connection():
    """Verificar conexión a MySQL si está configurado"""
    print_section("VERIFICACIÓN DE MYSQL")
    
    base_dir = Path(__file__).parent.parent
    sys.path.insert(0, str(base_dir))
    
    try:
        from config.environment import env
        
        if env.database_type == 'mysql':
            print_info("Intentando conectar a MySQL...")
            
            try:
                import pymysql
                conn = pymysql.connect(
                    host=env.mysql_host,
                    port=env.mysql_port,
                    user=env.mysql_user,
                    password=env.mysql_password,
                    charset='utf8mb4'
                )
                print_success(f"Conexión exitosa a MySQL en {env.mysql_host}:{env.mysql_port}")
                
                # Verificar base de datos
                cursor = conn.cursor()
                cursor.execute(f"SHOW DATABASES LIKE '{env.mysql_database}'")
                if cursor.fetchone():
                    print_success(f"Base de datos '{env.mysql_database}' existe")
                else:
                    print_warning(f"Base de datos '{env.mysql_database}' no existe")
                    print_info("Ejecute: python scripts/migrate_to_mysql.py")
                
                conn.close()
                return True
            except Exception as e:
                print_error(f"Error al conectar con MySQL: {e}")
                print_info("\nVerifique:")
                print_info("  1. MySQL Server está activo")
                print_info("  2. Credenciales en .env son correctas")
                print_info("  3. Usuario tiene permisos necesarios")
                return False
        else:
            print_info("Sistema configurado para usar SQLite")
            return True
    except Exception as e:
        print_warning(f"No se pudo verificar configuración: {e}")
        return True

def check_permissions():
    """Verificar permisos de archivos"""
    print_section("VERIFICACIÓN DE PERMISOS")
    
    base_dir = Path(__file__).parent.parent
    
    # Verificar permiso de escritura en data
    data_dir = base_dir / 'data'
    try:
        test_file = data_dir / 'test_write.tmp'
        test_file.write_text('test')
        test_file.unlink()
        print_success("Permisos de escritura en directorio 'data'")
        return True
    except Exception as e:
        print_error(f"No hay permisos de escritura en 'data': {e}")
        print_info("Verifique los permisos del directorio")
        return False

def print_summary(results):
    """Imprimir resumen de verificaciones"""
    print_section("RESUMEN")
    
    total = len(results)
    passed = sum(results.values())
    
    print(f"Verificaciones: {passed}/{total} exitosas\n")
    
    if passed == total:
        print_success("✓ Sistema listo para ejecutar")
        print_info("\nPara iniciar la aplicación:")
        print_info("  python main.py")
    else:
        print_warning("⚠ Hay problemas que deben resolverse")
        print_info("\nRevisión:")
        for check, result in results.items():
            status = "✓" if result else "✗"
            print(f"  {status} {check}")
    
    print()

def main():
    """Función principal"""
    print(f"\n{Colors.BOLD}Doña Rosa - Verificación del Sistema{Colors.END}")
    print("Version 1.0.0 - Sistema Integral de Gestión Comercial\n")
    
    results = {}
    
    results['Python'] = check_python_version()
    results['Dependencias'] = check_dependencies()
    results['Directorios'] = check_directories()
    results['Base de Datos'] = check_database()
    results['MySQL'] = check_mysql_connection()
    results['Permisos'] = check_permissions()
    
    print_summary(results)
    
    # Información adicional
    print_section("INFORMACIÓN ADICIONAL")
    print_info("Documentación completa: MEJORAS_PROFESIONALES.md")
    print_info("Configuración MySQL: .env.example")
    print_info("Script de migración: scripts/migrate_to_mysql.py")
    print_info("Logs del sistema: data/logs/")
    print()

if __name__ == "__main__":
    main()
