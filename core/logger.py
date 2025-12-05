import logging
import sys
from pathlib import Path
from datetime import datetime
from logging.handlers import RotatingFileHandler
from typing import Any

from config.environment import env


class Logger:
    def __init__(self) -> None:
        self._logger = logging.getLogger("donarosa")
        self._configure()

    def _configure(self) -> None:
        if getattr(self._logger, "handlers", None):
            return

        level = logging.DEBUG if env.debug else logging.INFO
        self._logger.setLevel(level)
        formatter = logging.Formatter("%(asctime)s - %(name)s - %(levelname)s - %(message)s")

        console = logging.StreamHandler(sys.stdout)
        console.setLevel(logging.DEBUG if env.debug else logging.INFO)
        console.setFormatter(formatter)
        self._logger.addHandler(console)

        try:
            logs_dir: Path = env.logs_path
            logs_dir.mkdir(parents=True, exist_ok=True)
            log_file = logs_dir / f"app_{datetime.now().strftime('%Y%m%d')}.log"
            file_handler = RotatingFileHandler(str(log_file), maxBytes=5 * 1024 * 1024, backupCount=7, encoding="utf-8")
            file_handler.setLevel(logging.INFO)
            file_handler.setFormatter(formatter)
            self._logger.addHandler(file_handler)
        except Exception:
            # Si no se puede crear el handler de archivo, continuar solo con consola
            self._logger.exception("No se pudo inicializar el handler de archivo de logs")

        self._logger.propagate = False

    def info(self, message: str, *args: Any, **kwargs: Any) -> None:
        self._logger.info(message, *args, **kwargs)

    def warning(self, message: str, *args: Any, **kwargs: Any) -> None:
        self._logger.warning(message, *args, **kwargs)

    def error(self, message: str, *args: Any, **kwargs: Any) -> None:
        self._logger.error(message, *args, **kwargs)

    def debug(self, message: str, *args: Any, **kwargs: Any) -> None:
        self._logger.debug(message, *args, **kwargs)

    def critical(self, message: str, *args: Any, **kwargs: Any) -> None:
        self._logger.critical(message, *args, **kwargs)

    def exception(self, message: str, *args: Any, **kwargs: Any) -> None:
        self._logger.exception(message, *args, **kwargs)

    def get_logger(self) -> logging.Logger:
        return self._logger


# Instancia global
logger = Logger()