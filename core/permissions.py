"""Gestión de permisos por rol y decoradores de control de acceso.

Provee enums de permisos/roles, un gestor central `PermissionManager` y
decoradores para proteger funciones y métodos en la aplicación.
"""

from enum import Enum
from functools import wraps
from typing import Any, Callable, Dict, Iterable, List, Optional, Set, TypeVar

from core.auth import AuthService
from core.exceptions import AuthorizationError
from core.logger import logger

F = TypeVar("F", bound=Callable[..., Any])


class Permission(Enum):
    """Permisos disponibles en el sistema"""
    # Gestión de ventas
    VENTAS_CREAR = "ventas:crear"
    VENTAS_VER = "ventas:ver"
    VENTAS_EDITAR = "ventas:editar"
    VENTAS_ELIMINAR = "ventas:eliminar"
    
    # Gestión de compras
    COMPRAS_CREAR = "compras:crear"
    COMPRAS_VER = "compras:ver"
    COMPRAS_EDITAR = "compras:editar"
    COMPRAS_ELIMINAR = "compras:eliminar"
    
    # Gestión de inventario
    INVENTARIO_VER = "inventario:ver"
    INVENTARIO_EDITAR = "inventario:editar"
    INVENTARIO_AJUSTAR = "inventario:ajustar"
    
    # Gestión de productos
    PRODUCTOS_CREAR = "productos:crear"
    PRODUCTOS_VER = "productos:ver"
    PRODUCTOS_EDITAR = "productos:editar"
    PRODUCTOS_ELIMINAR = "productos:eliminar"
    
    # Gestión de proveedores
    PROVEEDORES_CREAR = "proveedores:crear"
    PROVEEDORES_VER = "proveedores:ver"
    PROVEEDORES_EDITAR = "proveedores:editar"
    PROVEEDORES_ELIMINAR = "proveedores:eliminar"
    
    # Gestión de trabajadores
    TRABAJADORES_CREAR = "trabajadores:crear"
    TRABAJADORES_VER = "trabajadores:ver"
    TRABAJADORES_EDITAR = "trabajadores:editar"
    TRABAJADORES_ELIMINAR = "trabajadores:eliminar"
    
    # Gestión de usuarios
    USUARIOS_CREAR = "usuarios:crear"
    USUARIOS_VER = "usuarios:ver"
    USUARIOS_EDITAR = "usuarios:editar"
    USUARIOS_ELIMINAR = "usuarios:eliminar"
    USUARIOS_CAMBIAR_ROL = "usuarios:cambiar_rol"
    
    # Gestión de empresa
    EMPRESA_VER = "empresa:ver"
    EMPRESA_EDITAR = "empresa:editar"
    
    # Reportes
    REPORTES_VER = "reportes:ver"
    REPORTES_EXPORTAR = "reportes:exportar"
    REPORTES_AVANZADOS = "reportes:avanzados"
    
    # Configuración del sistema
    CONFIGURACION_VER = "configuracion:ver"
    CONFIGURACION_EDITAR = "configuracion:editar"
    
    # Respaldos
    BACKUP_CREAR = "backup:crear"
    BACKUP_RESTAURAR = "backup:restaurar"


class Role(Enum):
    """Roles del sistema"""
    ADMINISTRADOR = "admin"
    TRABAJADOR = "trabajador"
    SUPERVISOR = "supervisor"


class PermissionManager:
    """Gestor de permisos del sistema.

    El rol `admin` se trata como superusuario y tiene todos los permisos.
    """

    _ROLE_PERMISSIONS: Dict[str, Set[Permission]] = {
        Role.SUPERVISOR.value: {
            Permission.VENTAS_CREAR,
            Permission.VENTAS_VER,
            Permission.VENTAS_EDITAR,

            Permission.COMPRAS_CREAR,
            Permission.COMPRAS_VER,
            Permission.COMPRAS_EDITAR,

            Permission.INVENTARIO_VER,
            Permission.INVENTARIO_AJUSTAR,

            Permission.PRODUCTOS_VER,
            Permission.PRODUCTOS_EDITAR,

            Permission.PROVEEDORES_VER,
            Permission.PROVEEDORES_EDITAR,

            Permission.TRABAJADORES_VER,

            Permission.EMPRESA_VER,

            Permission.REPORTES_VER,
            Permission.REPORTES_EXPORTAR,

            Permission.CONFIGURACION_VER,
        },

        Role.TRABAJADOR.value: {
            Permission.VENTAS_CREAR,
            Permission.VENTAS_VER,

            Permission.INVENTARIO_VER,

            Permission.PRODUCTOS_VER,

            Permission.PROVEEDORES_VER,

            Permission.EMPRESA_VER,

            Permission.REPORTES_VER,
        },
    }

    @classmethod
    def has_permission(cls, permission: Permission, user: Optional[Any] = None) -> bool:
        """Verificar si el usuario (o usuario actual) tiene el permiso especificado."""
        if user is None:
            user = AuthService.get_current_user()

        if not user:
            return False

        user_role = getattr(user, "rol", None)
        if user_role == Role.ADMINISTRADOR.value:
            return True

        return permission in cls._ROLE_PERMISSIONS.get(user_role, set())

    @classmethod
    def has_any_permission(cls, permissions: Iterable[Permission], user: Optional[Any] = None) -> bool:
        return any(cls.has_permission(p, user) for p in permissions)

    @classmethod
    def has_all_permissions(cls, permissions: Iterable[Permission], user: Optional[Any] = None) -> bool:
        return all(cls.has_permission(p, user) for p in permissions)

    @classmethod
    def get_user_permissions(cls, user: Optional[Any] = None) -> Set[Permission]:
        if user is None:
            user = AuthService.get_current_user()

        if not user:
            return set()

        user_role = getattr(user, "rol", None)
        if user_role == Role.ADMINISTRADOR.value:
            return set(p for p in Permission)

        return cls._ROLE_PERMISSIONS.get(user_role, set())

    @classmethod
    def get_role_permissions(cls, role: str) -> Set[Permission]:
        if role == Role.ADMINISTRADOR.value:
            return set(p for p in Permission)
        return cls._ROLE_PERMISSIONS.get(role, set())

    @classmethod
    def is_admin(cls, user: Optional[Any] = None) -> bool:
        if user is None:
            user = AuthService.get_current_user()
        return bool(user and getattr(user, "rol", None) == Role.ADMINISTRADOR.value)

    @classmethod
    def is_supervisor(cls, user: Optional[Any] = None) -> bool:
        if user is None:
            user = AuthService.get_current_user()
        return bool(user and getattr(user, "rol", None) == Role.SUPERVISOR.value)

    @classmethod
    def is_trabajador(cls, user: Optional[Any] = None) -> bool:
        if user is None:
            user = AuthService.get_current_user()
        return bool(user and getattr(user, "rol", None) == Role.TRABAJADOR.value)


# Decoradores para control de acceso

def requires_permission(permission: Permission) -> Callable[[F], F]:
    """Decorador que requiere un permiso específico."""

    def decorator(func: F) -> F:
        @wraps(func)
        def wrapper(*args: Any, **kwargs: Any):
            if not PermissionManager.has_permission(permission):
                user = AuthService.get_current_user()
                username = getattr(user, "username", "Usuario no autenticado")
                logger.warning(
                    "Acceso denegado: %s intentó acceder a %s sin permiso %s",
                    username,
                    func.__name__,
                    permission.value,
                )
                raise AuthorizationError(
                    f"No tiene permisos para realizar esta acción. Se requiere: {permission.value}"
                )
            return func(*args, **kwargs)

        return wrapper  # type: ignore[return-value]

    return decorator


def requires_any_permission(*permissions: Permission) -> Callable[[F], F]:
    """Decorador que requiere al menos uno de los permisos especificados."""

    def decorator(func: F) -> F:
        @wraps(func)
        def wrapper(*args: Any, **kwargs: Any):
            if not PermissionManager.has_any_permission(permissions):
                user = AuthService.get_current_user()
                username = getattr(user, "username", "Usuario no autenticado")
                perm_names = ", ".join(p.value for p in permissions)
                logger.warning(
                    "Acceso denegado: %s intentó acceder a %s sin ninguno de los permisos requeridos: %s",
                    username,
                    func.__name__,
                    perm_names,
                )
                raise AuthorizationError(f"No tiene permisos para realizar esta acción. Se requiere uno de: {perm_names}")
            return func(*args, **kwargs)

        return wrapper  # type: ignore[return-value]

    return decorator


def requires_all_permissions(*permissions: Permission) -> Callable[[F], F]:
    """Decorador que requiere todos los permisos especificados."""

    def decorator(func: F) -> F:
        @wraps(func)
        def wrapper(*args: Any, **kwargs: Any):
            if not PermissionManager.has_all_permissions(permissions):
                user = AuthService.get_current_user()
                username = getattr(user, "username", "Usuario no autenticado")
                perm_names = ", ".join(p.value for p in permissions)
                logger.warning(
                    "Acceso denegado: %s intentó acceder a %s sin todos los permisos requeridos: %s",
                    username,
                    func.__name__,
                    perm_names,
                )
                raise AuthorizationError(f"No tiene permisos para realizar esta acción. Se requieren todos: {perm_names}")
            return func(*args, **kwargs)

        return wrapper  # type: ignore[return-value]

    return decorator


def requires_role(role: Role) -> Callable[[F], F]:
    """Decorador que requiere un rol específico."""

    def decorator(func: F) -> F:
        @wraps(func)
        def wrapper(*args: Any, **kwargs: Any):
            user = AuthService.get_current_user()
            if not user:
                raise AuthorizationError("Usuario no autenticado")

            user_role = getattr(user, "rol", None)
            if user_role != role.value:
                logger.warning(
                    "Acceso denegado: %s intentó acceder a %s sin el rol requerido: %s",
                    getattr(user, "username", "<unknown>"),
                    func.__name__,
                    role.value,
                )
                raise AuthorizationError(f"Acceso denegado. Se requiere rol: {role.value}")
            return func(*args, **kwargs)

        return wrapper  # type: ignore[return-value]

    return decorator

def admin_only(func: F) -> F:
    """Decorador que permite acceso solo a administradores."""

    @wraps(func)
    def wrapper(*args: Any, **kwargs: Any):
        if not PermissionManager.is_admin():
            user = AuthService.get_current_user()
            username = getattr(user, "username", "Usuario no autenticado")
            logger.warning(
                "Acceso denegado: %s intentó acceder a %s (solo administradores)",
                username,
                func.__name__,
            )
            raise AuthorizationError("Esta acción solo está disponible para administradores")
        return func(*args, **kwargs)

    return wrapper  # type: ignore[return-value]
