from functools import wraps
from typing import Callable, Iterable, Union, TypeVar, Any

from core.auth import AuthService
from core.exceptions import AuthorizationError

F = TypeVar("F", bound=Callable[..., Any])


def requires_role(required_role: Union[str, Iterable[str]]) -> Callable[[F], F]:
    """Decorador que asegura que el usuario autenticado tenga el/los rol(es) requerido(s).

    `required_role` puede ser un string o un iterable de strings.
    Lanza `AuthorizationError` si no está autenticado o no tiene el/los rol(es).
    """

    roles = {required_role} if isinstance(required_role, str) else set(required_role)

    def decorator(func: F) -> F:
        @wraps(func)
        def wrapper(*args: Any, **kwargs: Any):
            user = AuthService.get_current_user()
            if not user:
                raise AuthorizationError("No autenticado")
            user_role = getattr(user, "rol", None)
            if user_role not in roles:
                raise AuthorizationError(f"Acceso denegado: se requiere rol {roles}")
            return func(*args, **kwargs)

        return wrapper  # type: ignore[return-value]

    return decorator


def requires_permission(permission: str) -> Callable[[F], F]:
    """Decorador que asegura que el usuario tenga permiso para una acción.

    Usa `AuthService.has_permission(permission)`.
    """

    def decorator(func: F) -> F:
        @wraps(func)
        def wrapper(*args: Any, **kwargs: Any):
            if not AuthService.has_permission(permission):
                raise AuthorizationError(f"Permisos insuficientes: {permission}")
            return func(*args, **kwargs)

        return wrapper  # type: ignore[return-value]

    return decorator
