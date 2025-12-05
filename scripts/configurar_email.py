"""Script de ayuda para configurar credenciales de email"""
import os
import sys

# Agregar el directorio raíz al path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config.email_config import EmailConfig
from core.logger import logger


def main():
    """Configurar credenciales de email"""
    print("="*70)
    print("🔧 CONFIGURACIÓN DE EMAIL - SISTEMA DOÑA ROSA")
    print("="*70)
    print()
    
    # Verificar estado actual
    if EmailConfig.is_configured():
        print("✅ Las credenciales de email YA están configuradas")
        print(f"   Email configurado: {EmailConfig.RECIPIENT_EMAIL}")
        print()
        respuesta = input("¿Deseas reconfigurar? (s/n): ").lower()
        if respuesta != 's':
            print("\n👋 Saliendo...")
            return
    else:
        print("⚠️  Las credenciales de email NO están configuradas")
        print("   Los mensajes se guardarán localmente en data/logs/")
        print()
    
    print(EmailConfig.get_config_instructions())
    print()
    
    # Opción de configuración
    print("Opciones de configuración:")
    print("1. Configurar mediante variable de entorno (Recomendado)")
    print("2. Crear archivo de credenciales (Solo desarrollo)")
    print("3. Ver instrucciones detalladas")
    print("4. Salir")
    print()
    
    opcion = input("Selecciona una opción (1-4): ").strip()
    
    if opcion == "1":
        configurar_variable_entorno()
    elif opcion == "2":
        configurar_archivo()
    elif opcion == "3":
        mostrar_instrucciones_detalladas()
    else:
        print("\n👋 Saliendo...")


def configurar_variable_entorno():
    """Configurar variable de entorno"""
    print("\n" + "="*70)
    print("CONFIGURAR VARIABLE DE ENTORNO")
    print("="*70)
    print()
    print("1. Obtén tu contraseña de aplicación:")
    print("   → https://myaccount.google.com/apppasswords")
    print()
    print("2. Ejecuta el siguiente comando según tu sistema:")
    print()
    print("   Windows (PowerShell):")
    print('   $env:GMAIL_APP_PASSWORD="tu_contraseña_aquí"')
    print()
    print("   Windows (CMD):")
    print('   set GMAIL_APP_PASSWORD=tu_contraseña_aquí')
    print()
    print("   Linux/Mac:")
    print('   export GMAIL_APP_PASSWORD=tu_contraseña_aquí')
    print()
    print("3. Para hacer permanente (Windows PowerShell):")
    print('   [Environment]::SetEnvironmentVariable("GMAIL_APP_PASSWORD", "tu_contraseña", "User")')
    print()
    print("⚠️  IMPORTANTE: Reinicia la aplicación después de configurar")
    print()


def configurar_archivo():
    """Crear archivo de credenciales"""
    print("\n" + "="*70)
    print("CREAR ARCHIVO DE CREDENCIALES")
    print("="*70)
    print()
    
    # Obtener contraseña
    print("Ingresa tu contraseña de aplicación de Gmail:")
    print("(Obténla en: https://myaccount.google.com/apppasswords)")
    print()
    password = input("Contraseña: ").strip()
    
    if not password:
        print("\n❌ Error: La contraseña no puede estar vacía")
        return
    
    if len(password) != 16 or ' ' in password:
        print("\n⚠️  Advertencia: La contraseña de aplicación de Gmail tiene 16 caracteres sin espacios")
        respuesta = input("¿Continuar de todos modos? (s/n): ").lower()
        if respuesta != 's':
            return
    
    # Crear archivo
    config_dir = os.path.join(os.path.dirname(__file__), '..', 'config')
    config_file = os.path.join(config_dir, '.email_credentials')
    
    try:
        with open(config_file, 'w') as f:
            f.write(password)
        
        print(f"\n✅ Archivo creado exitosamente: {config_file}")
        print("\n⚠️  IMPORTANTE:")
        print("   • Este archivo está en .gitignore (no se subirá a Git)")
        print("   • Guarda tu contraseña en un lugar seguro")
        print("   • No compartas este archivo")
        print()
        
        # Verificar
        if EmailConfig.is_configured():
            print("✅ ¡Configuración verificada correctamente!")
            print(f"   Email configurado: {EmailConfig.RECIPIENT_EMAIL}")
        else:
            print("⚠️  No se pudo verificar la configuración")
    
    except Exception as e:
        print(f"\n❌ Error al crear archivo: {e}")


def mostrar_instrucciones_detalladas():
    """Mostrar instrucciones detalladas"""
    print("\n" + "="*70)
    print("INSTRUCCIONES DETALLADAS")
    print("="*70)
    print()
    print("📖 Lee el archivo: docs/CONFIGURACION_EMAIL.md")
    print()
    print("Pasos resumidos:")
    print()
    print("1️⃣  Habilitar verificación en dos pasos en Gmail")
    print("   → https://myaccount.google.com/security")
    print()
    print("2️⃣  Generar contraseña de aplicación")
    print("   → https://myaccount.google.com/apppasswords")
    print("   → Selecciona: Otra (nombre personalizado)")
    print("   → Nombre: Doña Rosa Sistema")
    print("   → Copia la contraseña de 16 caracteres")
    print()
    print("3️⃣  Configurar la contraseña (elige una opción):")
    print()
    print("   A) Variable de entorno (Recomendado):")
    print('      $env:GMAIL_APP_PASSWORD="tu_contraseña"')
    print()
    print("   B) Archivo de credenciales:")
    print("      Crear: config/.email_credentials")
    print("      Contenido: solo la contraseña (sin comillas)")
    print()
    print("4️⃣  Reiniciar la aplicación")
    print()
    print("5️⃣  Probar enviando un mensaje desde el formulario de soporte")
    print()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 Operación cancelada por el usuario")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        logger.error(f"Error en configuración de email: {e}")
