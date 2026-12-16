"""Bonos de familia numerosa autorizados por el gestor local de la demo."""

import hashlib
import secrets
import sqlite3
import time
from pathlib import Path

from cryptography.fernet import Fernet

from app.models.database import conexion

VIGENCIA_SEGUNDOS = 24 * 60 * 60


def _destino(direccion: object) -> bytes:
    if not isinstance(direccion, str) or not 5 <= len(direccion.strip()) <= 160:
        raise ValueError("Introduce la dirección ficticia asociada al bono.")
    return " ".join(direccion.casefold().split()).encode()


def emitir(ruta: Path, cifrado: Fernet, direccion: object) -> str:
    """Emite un bono válido durante 24 horas para un único pedido.

    Args:
        ruta: Base de datos del comercio.
        cifrado: Clave de cifrado de las direcciones.
        direccion: Dirección ficticia autorizada por el gestor.

    Returns:
        Código que el comprador puede canjear.

    Raises:
        ValueError: La dirección tiene un formato inválido.
    """
    destino = cifrado.encrypt(_destino(direccion))
    codigo = secrets.token_hex(8).upper()
    with conexion(ruta) as db:
        db.execute("DELETE FROM bonos_familia WHERE vence<=?", (int(time.time()),))
        db.execute(
            "INSERT INTO bonos_familia VALUES(?, ?, ?)",
            (
                hashlib.sha256(codigo.encode()).hexdigest(),
                destino,
                int(time.time()) + VIGENCIA_SEGUNDOS,
            ),
        )
    return codigo


def comprobar(db: sqlite3.Connection, cifrado: Fernet, datos: dict) -> str:
    """Comprueba el bono en la transacción del pedido.

    Args:
        db: Conexión que contiene los bonos emitidos.
        cifrado: Clave para leer la dirección autorizada.
        datos: Código y dirección facilitados en el carrito.

    Returns:
        Huella del bono que se consume al confirmar la compra.

    Raises:
        ValueError: El bono o la dirección son inválidos o el bono ha caducado.
    """
    codigo = datos.get("bono")
    if not isinstance(codigo, str):
        raise ValueError("Necesitas un bono de familia numerosa autorizado.")
    huella = hashlib.sha256(codigo.strip().upper().encode()).hexdigest()
    fila = db.execute(
        "SELECT destino FROM bonos_familia WHERE huella=? AND vence>?",
        (huella, int(time.time())),
    ).fetchone()
    if not fila or cifrado.decrypt(fila[0]) != _destino(datos.get("direccion")):
        raise ValueError(
            "El bono no es válido para esta dirección, ha caducado o ya se usó."
        )
    return huella
