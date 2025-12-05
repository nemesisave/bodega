"""Configuración de Email para el sistema"""
import os
from core.logger import logger


class EmailConfig:
    """Configuración centralizada para el envío de correos"""
    
    # Configuración SMTP de Gmail
    SMTP_SERVER = "smtp.gmail.com"
    SMTP_PORT = 587
    
    # Email de destino (donde llegarán las solicitudes de soporte)
    RECIPIENT_EMAIL = "zunigaezer1@gmail.com"
    
    # Email del remitente (debe ser el mismo que RECIPIENT_EMAIL para Gmail)
    SENDER_EMAIL = "zunigaezer1@gmail.com"
    SENDER_NAME = "Sistema Doña Rosa"
    
    # Contraseña de aplicación de Gmail
    # IMPORTANTE: Configura esto en variables de entorno o archivo .env
    # Para obtener una contraseña de aplicación:
    # 1. Ve a https://myaccount.google.com/apppasswords
    # 2. Genera una contraseña de aplicación
    # 3. Guárdala de forma segura
    
    @staticmethod
    def get_smtp_password():
        """Obtener contraseña SMTP desde variables de entorno"""
        # Primero intenta desde variable de entorno
        password = os.environ.get('GMAIL_APP_PASSWORD')
        
        if not password:
            # Intenta leer desde archivo local (solo desarrollo)
            try:
                config_file = os.path.join(
                    os.path.dirname(__file__), 
                    '.email_credentials'
                )
                if os.path.exists(config_file):
                    with open(config_file, 'r') as f:
                        password = f.read().strip()
            except Exception as e:
                logger.debug(f"No se pudo leer archivo de credenciales: {e}")
        
        return password
    
    @staticmethod
    def is_configured():
        """Verificar si el email está configurado"""
        return EmailConfig.get_smtp_password() is not None
    
    @staticmethod
    def get_config_instructions():
        """Obtener instrucciones de configuración"""
        return """
╔══════════════════════════════════════════════════════════════╗
║           CONFIGURACIÓN DE EMAIL - GMAIL SMTP                ║
╚══════════════════════════════════════════════════════════════╝

Para habilitar el envío de correos, sigue estos pasos:

📧 OPCIÓN 1: Variable de Entorno (Recomendado)
   1. Obtén una contraseña de aplicación de Gmail:
      → https://myaccount.google.com/apppasswords
   2. Crea la variable de entorno:
      Windows (CMD):
      set GMAIL_APP_PASSWORD=tu_contraseña_aquí
      
      Windows (PowerShell):
      $env:GMAIL_APP_PASSWORD="tu_contraseña_aquí"
      
      Linux/Mac:
      export GMAIL_APP_PASSWORD=tu_contraseña_aquí

📄 OPCIÓN 2: Archivo de Configuración (Solo Desarrollo)
   1. Crea el archivo: config/.email_credentials
   2. Escribe solo la contraseña de aplicación (sin espacios)
   
⚠️  IMPORTANTE:
   • Nunca compartas tu contraseña de aplicación
   • No subas el archivo .email_credentials a Git
   • Usa autenticación de 2 pasos en tu cuenta de Gmail
   
ℹ️  NOTA:
   Si no configuras las credenciales, los mensajes se guardarán
   localmente en: data/logs/soporte_*.txt
        """
