"""Auditoría local con salida en consola y rotación de ficheros."""

import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path

LOGGER = logging.getLogger("resceu")
MAX_BYTES = 1_000_000
COPIAS = 3


def configurar_logger(carpeta: Path) -> None:
    """Configura una sola pareja de handlers por proceso en el arranque."""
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
