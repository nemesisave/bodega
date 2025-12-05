"""Servicio de gestión de usuarios del sistema"""

from typing import List, Optional
from datetime import datetime

from config.database import db
from models.usuario import Usuario
from core.logger import logger
from core.security import security
from core.exceptions import ValidationError
from core.permissions import Permission, PermissionManager, admin_only


class UsuarioService:
    """Servicio para gestión de usuarios"""
    
    @staticmethod
    @admin_only
    def crear_usuario(username: str, password: str, nombre: str, 
                      email: str, rol: str = 'trabajador') -> Usuario:
        """Crear un nuevo usuario"""
        try:
            # Validaciones
            if not username or len(username) < 3:
                raise ValidationError("El nombre de usuario debe tener al menos 3 caracteres")
            
            if not password or len(password) < 6:
                raise ValidationError("La contraseña debe tener al menos 6 caracteres")
            
            if not nombre:
                raise ValidationError("El nombre es requerido")
            
            if rol not in ['admin', 'trabajador', 'supervisor']:
                raise ValidationError("Rol inválido")
            
            # Verificar si el usuario ya existe
            query = "SELECT id FROM usuarios WHERE username = %s"
            resultado = db.execute_query(query, (username,))
            if resultado:
                raise ValidationError(f"El usuario '{username}' ya existe")
            
            # Hash de la contraseña
            password_hash = security.hash_password(password)
            
            # Crear usuario
            query = """
                INSERT INTO usuarios (username, password_hash, nombre, email, rol, activo)
                VALUES (%s, %s, %s, %s, %s, %s)
            """
            usuario_id = db.execute_query(
                query,
                (username, password_hash, nombre, email, rol, True)
            )
            
            logger.info(f"Usuario creado: {username} (ID: {usuario_id})")
            
            # Retornar el usuario creado
            return UsuarioService.obtener_por_id(usuario_id)
            
        except ValidationError:
            raise
        except Exception as e:
            logger.error(f"Error al crear usuario: {e}")
            raise Exception(f"Error al crear usuario: {str(e)}")
    
    @staticmethod
    @admin_only
    def actualizar_usuario(usuario_id: int, nombre: Optional[str] = None,
                           email: Optional[str] = None, rol: Optional[str] = None,
                           activo: Optional[bool] = None) -> Usuario:
        """Actualizar datos de un usuario"""
        try:
            # Verificar que el usuario existe
            usuario = UsuarioService.obtener_por_id(usuario_id)
            if not usuario:
                raise ValidationError(f"Usuario con ID {usuario_id} no encontrado")
            
            # Preparar campos a actualizar
            updates = []
            params = []
            
            if nombre is not None:
                if not nombre:
                    raise ValidationError("El nombre no puede estar vacío")
                updates.append("nombre = %s")
                params.append(nombre)
            
            if email is not None:
                updates.append("email = %s")
                params.append(email)
            
            if rol is not None:
                if rol not in ['admin', 'trabajador', 'supervisor']:
                    raise ValidationError("Rol inválido")
                updates.append("rol = %s")
                params.append(rol)
            
            if activo is not None:
                updates.append("activo = %s")
                params.append(activo)
            
            if not updates:
                return usuario
            
            # Ejecutar actualización
            params.append(usuario_id)
            query = f"UPDATE usuarios SET {', '.join(updates)} WHERE id = %s"
            db.execute_query(query, tuple(params))
            
            logger.info(f"Usuario actualizado: {usuario.username} (ID: {usuario_id})")
            
            # Retornar usuario actualizado
            return UsuarioService.obtener_por_id(usuario_id)
            
        except ValidationError:
            raise
        except Exception as e:
            logger.error(f"Error al actualizar usuario: {e}")
            raise Exception(f"Error al actualizar usuario: {str(e)}")
    
    @staticmethod
    @admin_only
    def cambiar_password(usuario_id: int, nueva_password: str) -> bool:
        """Cambiar la contraseña de un usuario"""
        try:
            # Validar contraseña
            if not nueva_password or len(nueva_password) < 6:
                raise ValidationError("La contraseña debe tener al menos 6 caracteres")
            
            # Verificar que el usuario existe
            usuario = UsuarioService.obtener_por_id(usuario_id)
            if not usuario:
                raise ValidationError(f"Usuario con ID {usuario_id} no encontrado")
            
            # Hash de la nueva contraseña
            password_hash = security.hash_password(nueva_password)
            
            # Actualizar contraseña
            query = "UPDATE usuarios SET password_hash = %s WHERE id = %s"
            db.execute_query(query, (password_hash, usuario_id))
            
            logger.info(f"Contraseña actualizada para usuario: {usuario.username}")
            return True
            
        except ValidationError:
            raise
        except Exception as e:
            logger.error(f"Error al cambiar contraseña: {e}")
            raise Exception(f"Error al cambiar contraseña: {str(e)}")
    
    @staticmethod
    @admin_only
    def eliminar_usuario(usuario_id: int) -> bool:
        """Eliminar (desactivar) un usuario"""
        try:
            # Verificar que el usuario existe
            usuario = UsuarioService.obtener_por_id(usuario_id)
            if not usuario:
                raise ValidationError(f"Usuario con ID {usuario_id} no encontrado")
            
            # No permitir eliminar el propio usuario
            from core.auth import AuthService
            current_user = AuthService.get_current_user()
            if current_user and current_user.id == usuario_id:
                raise ValidationError("No puede eliminar su propio usuario")
            
            # Desactivar usuario (soft delete)
            query = "UPDATE usuarios SET activo = %s WHERE id = %s"
            db.execute_query(query, (False, usuario_id))
            
            logger.info(f"Usuario desactivado: {usuario.username}")
            return True
            
        except ValidationError:
            raise
        except Exception as e:
            logger.error(f"Error al eliminar usuario: {e}")
            raise Exception(f"Error al eliminar usuario: {str(e)}")
    
    @staticmethod
    def obtener_todos(incluir_inactivos: bool = False) -> List[Usuario]:
        """Obtener todos los usuarios"""
        try:
            if incluir_inactivos:
                query = "SELECT * FROM usuarios ORDER BY nombre"
            else:
                query = "SELECT * FROM usuarios WHERE activo = %s ORDER BY nombre"
                
            resultado = db.execute_query(
                query,
                (True,) if not incluir_inactivos else ()
            )
            
            usuarios = []
            for row in resultado:
                usuarios.append(Usuario.from_dict(dict(row)))
            
            return usuarios
            
        except Exception as e:
            logger.error(f"Error al obtener usuarios: {e}")
            return []
    
    @staticmethod
    def obtener_por_id(usuario_id: int) -> Optional[Usuario]:
        """Obtener un usuario por su ID"""
        try:
            query = "SELECT * FROM usuarios WHERE id = %s"
            resultado = db.execute_query(query, (usuario_id,))
            
            if not resultado:
                return None
            
            return Usuario.from_dict(dict(resultado[0]))
            
        except Exception as e:
            logger.error(f"Error al obtener usuario: {e}")
            return None
    
    @staticmethod
    def obtener_por_username(username: str) -> Optional[Usuario]:
        """Obtener un usuario por su nombre de usuario"""
        try:
            query = "SELECT * FROM usuarios WHERE username = %s"
            resultado = db.execute_query(query, (username,))
            
            if not resultado:
                return None
            
            return Usuario.from_dict(dict(resultado[0]))
            
        except Exception as e:
            logger.error(f"Error al obtener usuario: {e}")
            return None
    
    @staticmethod
    def obtener_por_rol(rol: str) -> List[Usuario]:
        """Obtener usuarios por rol"""
        try:
            query = "SELECT * FROM usuarios WHERE rol = %s AND activo = %s ORDER BY nombre"
            resultado = db.execute_query(query, (rol, True))
            
            usuarios = []
            for row in resultado:
                usuarios.append(Usuario.from_dict(dict(row)))
            
            return usuarios
            
        except Exception as e:
            logger.error(f"Error al obtener usuarios por rol: {e}")
            return []
    
    @staticmethod
    def buscar_usuarios(termino: str) -> List[Usuario]:
        """Buscar usuarios por nombre o username"""
        try:
            termino_like = f"%{termino}%"
            query = """
                SELECT * FROM usuarios 
                WHERE (nombre LIKE %s OR username LIKE %s) AND activo = %s
                ORDER BY nombre
            """
            resultado = db.execute_query(query, (termino_like, termino_like, True))
            
            usuarios = []
            for row in resultado:
                usuarios.append(Usuario.from_dict(dict(row)))
            
            return usuarios
            
        except Exception as e:
            logger.error(f"Error al buscar usuarios: {e}")
            return []
    
    @staticmethod
    def contar_usuarios_por_rol() -> dict:
        """Contar usuarios por rol"""
        try:
            query = """
                SELECT rol, COUNT(*) as total 
                FROM usuarios 
                WHERE activo = %s 
                GROUP BY rol
            """
            resultado = db.execute_query(query, (True,))
            
            conteo = {
                'admin': 0,
                'supervisor': 0,
                'trabajador': 0
            }
            
            for row in resultado:
                rol = dict(row)['rol']
                total = dict(row)['total']
                conteo[rol] = total
            
            return conteo
            
        except Exception as e:
            logger.error(f"Error al contar usuarios: {e}")
            return {'admin': 0, 'supervisor': 0, 'trabajador': 0}
