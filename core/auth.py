from typing import Optional, List, Dict, Any
from config.database import db
from models.usuario import Usuario
from core.exceptions import AuthenticationError, ValidationError, DatabaseError
from core.logger import logger
from core.security import security
from datetime import datetime


class AuthService:
    """Servicio de autenticación y gestión de usuarios."""

    _current_user: Optional[Usuario] = None

    @classmethod
    def _row_to_usuario(cls, row: Dict[str, Any]) -> Usuario:
        created_at_value = row.get("created_at")
        if isinstance(created_at_value, str):
            created_at = datetime.fromisoformat(created_at_value) if created_at_value else None
        else:
            created_at = created_at_value

        return Usuario(
            id=row.get("id"),
            username=row.get("username"),
            password_hash=row.get("password_hash"),
            nombre=row.get("nombre"),
            email=row.get("email"),
            rol=row.get("rol"),
            activo=row.get("activo"),
            created_at=created_at,
        )

    @classmethod
    def login(cls, username: str, password: str) -> Usuario:
        if not username or not password:
            raise AuthenticationError("Usuario y contraseña son requeridos")

        query = "SELECT * FROM usuarios WHERE username = ? AND activo = 1"
        try:
            results = db.execute_query(query, (username,))
        except Exception as e:
            logger.exception("Error ejecutando consulta de login")
            raise DatabaseError("Error al acceder a la base de datos") from e

        if not results:
            raise AuthenticationError("Usuario o contraseña incorrectos")

        usuario_data = dict(results[0])

        if not security.verify_password(password, usuario_data.get("password_hash")):
            raise AuthenticationError("Usuario o contraseña incorrectos")

        usuario = cls._row_to_usuario(usuario_data)
        cls._current_user = usuario
        logger.info("Usuario %s ha iniciado sesión", username)
        return usuario

    @classmethod
    def logout(cls) -> None:
        if cls._current_user:
            logger.info("Usuario %s ha cerrado sesión", getattr(cls._current_user, "username", "<unknown>"))
            cls._current_user = None

    @classmethod
    def get_current_user(cls) -> Optional[Usuario]:
        return cls._current_user

    @classmethod
    def is_authenticated(cls) -> bool:
        return cls._current_user is not None

    @classmethod
    def has_permission(cls, permission: str) -> bool:
        if not cls._current_user:
            return False

        if getattr(cls._current_user, "rol", None) == "admin":
            return True

        trabajador_permissions = ["ventas", "consulta"]
        return permission in trabajador_permissions

    @classmethod
    def cambiar_password(cls, current_password: str, new_password: str) -> bool:
        if not cls._current_user:
            raise AuthenticationError("No hay usuario autenticado")

        if not security.verify_password(current_password, cls._current_user.password_hash):
            raise AuthenticationError("Contraseña actual incorrecta")

        if len(new_password) < 6:
            raise ValidationError("La nueva contraseña debe tener al menos 6 caracteres")

        try:
            new_password_hash = security.hash_password(new_password)
            query = "UPDATE usuarios SET password_hash = ? WHERE id = ?"
            db.execute_query(query, (new_password_hash, cls._current_user.id))
            cls._current_user.password_hash = new_password_hash
            logger.info("Contraseña cambiada para usuario %s", cls._current_user.username)
            return True
        except (AuthenticationError, ValidationError):
            raise
        except Exception as e:
            logger.exception("Error cambiando contraseña")
            raise DatabaseError("Error al cambiar contraseña") from e

    @classmethod
    def crear_usuario(cls, usuario: Usuario, password: str) -> int:
        if not cls._current_user or getattr(cls._current_user, "rol", None) != "admin":
            raise AuthenticationError("No tiene permisos para crear usuarios")

        if not usuario.username or not password:
            raise ValidationError("Usuario y contraseña son obligatorios")

        if len(password) < 6:
            raise ValidationError("La contraseña debe tener al menos 6 caracteres")

        if usuario.email and not security.validate_email(usuario.email):
            raise ValidationError("Email inválido")

        try:
            query_check = "SELECT id FROM usuarios WHERE username = ?"
            existing = db.execute_query(query_check, (usuario.username,))
            if existing:
                raise ValidationError("El nombre de usuario ya existe")

            password_hash = security.hash_password(password)
            usuario.password_hash = password_hash

            query = (
                "INSERT INTO usuarios (username, password_hash, nombre, email, rol, activo) "
                "VALUES (?, ?, ?, ?, ?, ?)"
            )
            params = (
                usuario.username,
                usuario.password_hash,
                usuario.nombre,
                usuario.email,
                usuario.rol,
                usuario.activo,
            )

            usuario_id = db.execute_query(query, params)
            logger.info("Usuario creado: %s por %s", usuario.username, cls._current_user.username)
            return usuario_id
        except (AuthenticationError, ValidationError):
            raise
        except Exception as e:
            logger.exception("Error creando usuario")
            raise DatabaseError("Error al crear usuario") from e

    @classmethod
    def obtener_usuarios(cls) -> List[Usuario]:
        if not cls._current_user or getattr(cls._current_user, "rol", None) != "admin":
            raise AuthenticationError("No tiene permisos para ver usuarios")

        try:
            query = "SELECT * FROM usuarios ORDER BY username"
            results = db.execute_query(query)

            usuarios: List[Usuario] = []
            for row in results:
                usuario_data = dict(row)
                usuarios.append(cls._row_to_usuario(usuario_data))

            return usuarios
        except AuthenticationError:
            raise
        except Exception as e:
            logger.exception("Error obteniendo usuarios")
            raise DatabaseError("Error al obtener usuarios") from e