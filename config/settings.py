from urllib.parse import quote_plus

from .environment import env

class Settings:
    """Configuración general de la aplicación"""
    
    # Configuración de la aplicación
    APP_NAME = "Doña Rosa - Sistema de Gestión"
    APP_VERSION = "1.0.0"
    COMPANY_NAME = "Bodega Doña Rosa"
    
    # Configuración de la base de datos
    if env.database_type == "mysql":
        _db_user = quote_plus(env.mysql_user or "")
        _db_password = quote_plus(env.mysql_password or "")
        auth_part = _db_user if not _db_password else f"{_db_user}:{_db_password}"
        DATABASE_URL = (
            f"mysql+pymysql://{auth_part}@{env.mysql_host}:{env.mysql_port}/{env.mysql_database}"
        )
    else:
        DATABASE_URL = f"sqlite:///{env.database_path}"
    
    # Configuración de la UI
    WINDOW_SIZE = "1200x800"
    THEME = "default"  # default, dark
    
    # Configuración de seguridad
    SESSION_TIMEOUT = 3600  # 1 hora en segundos
    MAX_LOGIN_ATTEMPTS = 3
    
    # Configuración de negocio
    IVA_PERCENT = 0.18  # 18% IGV (Perú)
    STOCK_MINIMO = 10
    STOCK_MAXIMO = 100

# Instancia global
settings = Settings()