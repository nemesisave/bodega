class DoñaRosaException(Exception):
    """Excepción base para la aplicación."""


class AuthenticationError(DoñaRosaException):
    """Error de autenticación."""


class DatabaseError(DoñaRosaException):
    """Error de base de datos."""


class ValidationError(DoñaRosaException):
    """Error de validación de datos."""


class BusinessLogicError(DoñaRosaException):
    """Error de lógica de negocio."""


class AuthorizationError(DoñaRosaException):
    """Error de autorización / permisos."""


class InsufficientStockError(BusinessLogicError):
    """Error por stock insuficiente."""


__all__ = [
    "DoñaRosaException",
    "AuthenticationError",
    "DatabaseError",
    "ValidationError",
    "BusinessLogicError",
    "AuthorizationError",
    "InsufficientStockError",
]