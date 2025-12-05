import hashlib
import re
import secrets
import string
from typing import ClassVar, Optional

from core.logger import logger


class Security:
    _SALT_BYTES: ClassVar[int] = 16
    _PASSWORD_SEPARATOR: ClassVar[str] = "$"
    _PASSWORD_ALPHABET: ClassVar[str] = string.ascii_letters + string.digits + "!@#$%"
    _EMAIL_REGEX: ClassVar[re.Pattern[str]] = re.compile(r"^[\w\.-]+@[\w\.-]+\.[a-zA-Z]{2,}$")
    _SANITIZE_TABLE: ClassVar[dict[int, None]] = str.maketrans({c: None for c in ";\"'\\<>|&"})

    @classmethod
    def hash_password(cls, password: str) -> str:
        salt = secrets.token_hex(cls._SALT_BYTES)
        password_hash = hashlib.sha256(f"{password}{salt}".encode("utf-8")).hexdigest()
        return f"{salt}{cls._PASSWORD_SEPARATOR}{password_hash}"

    @classmethod
    def verify_password(cls, password: str, hashed_password: str) -> bool:
        try:
            salt, stored_hash = hashed_password.split(cls._PASSWORD_SEPARATOR, 1)
            password_hash = hashlib.sha256(f"{password}{salt}".encode("utf-8")).hexdigest()
            return secrets.compare_digest(password_hash, stored_hash)
        except ValueError:
            logger.error("Formato de hash inválido para verificación de contraseña")
            return False
        except Exception as exc:
            logger.error("Error verificando contraseña: %s", exc)
            return False

    @classmethod
    def generate_random_password(cls, length: int = 12, alphabet: Optional[str] = None) -> str:
        alphabet_to_use = alphabet or cls._PASSWORD_ALPHABET
        return "".join(secrets.choice(alphabet_to_use) for _ in range(max(length, 8)))

    @staticmethod
    def generate_token(length: int = 32) -> str:
        return secrets.token_urlsafe(length)

    @staticmethod
    def validate_rut(rut: str) -> bool:
        try:
            if not rut:
                return False
            cleaned = rut.upper().replace(".", "").replace("-", "")
            if len(cleaned) < 2 or not cleaned[:-1].isdigit():
                return False

            cuerpo, dv = cleaned[:-1], cleaned[-1]
            suma = 0
            multiplo = 2
            for digit in reversed(cuerpo):
                suma += int(digit) * multiplo
                multiplo = multiplo + 1 if multiplo < 7 else 2

            resto = suma % 11
            dv_calculado = "0" if resto == 0 else str(11 - resto)
            if dv_calculado == "11":
                dv_calculado = "0"
            elif dv_calculado == "10":
                dv_calculado = "K"

            return dv == dv_calculado
        except Exception:
            return False

    @staticmethod
    def validate_ruc(ruc: str) -> bool:
        """Validar RUC peruano (11 dígitos)."""
        try:
            if not ruc:
                return False
            cleaned = ruc.strip()
            if not cleaned.isdigit() or len(cleaned) != 11:
                return False

            # Prefijos válidos SUNAT
            if cleaned[:2] not in {"10", "15", "16", "17", "20"}:
                return False

            weights = [5, 4, 3, 2, 7, 6, 5, 4, 3, 2]
            total = sum(int(d) * w for d, w in zip(cleaned[:-1], weights))
            remainder = total % 11
            check = 11 - remainder
            if check == 10:
                check = 0
            elif check == 11:
                check = 1

            return check == int(cleaned[-1])
        except Exception:
            return False

    @classmethod
    def validate_email(cls, email: Optional[str]) -> bool:
        if not email:
            return False
        return bool(cls._EMAIL_REGEX.match(email.strip()))

    @classmethod
    def sanitize_input(cls, text: Optional[str]) -> Optional[str]:
        if text is None:
            return None
        sanitized = text.translate(cls._SANITIZE_TABLE)
        return sanitized.strip()


security = Security()