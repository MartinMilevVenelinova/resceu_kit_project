"""Auditoría local con salida en consola y rotación de ficheros."""

import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path

LOGGER = logging.getLogger("resceu")
MAX_BYTES = 1_000_000
COPIAS = 3


def configurar_logger(carpeta: Path) -> None:
    """Activa la auditoría en consola y archivo rotativo.

    Args:
        carpeta: Directorio donde se creará resceu_sistema.log.
    """
    if LOGGER.handlers:
        return
    carpeta.mkdir(parents=True, exist_ok=True)
    archivo = RotatingFileHandler(
        carpeta / "resceu_sistema.log",
        maxBytes=MAX_BYTES,
        backupCount=COPIAS,
        encoding="utf-8",
    )
    formato = logging.Formatter("%(asctime)s [%(levelname)s] %(name)s: %(message)s")
    for handler in (archivo, logging.StreamHandler()):
        handler.setFormatter(formato)
        LOGGER.addHandler(handler)
    LOGGER.setLevel(logging.INFO)
    LOGGER.propagate = False
