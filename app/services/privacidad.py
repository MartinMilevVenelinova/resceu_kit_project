"""Protección de direcciones con una clave local independiente del inventario."""

from pathlib import Path

from cryptography.fernet import Fernet

from app.models.database import conexion


def cargar_clave(carpeta: Path) -> Fernet:
    """Carga o crea la clave en un almacén independiente y transaccional."""
    carpeta.mkdir(parents=True, exist_ok=True)
    with conexion(carpeta / "direcciones.key") as llavero:
        llavero.execute("BEGIN IMMEDIATE")
        llavero.execute("CREATE TABLE IF NOT EXISTS secreto(clave BLOB NOT NULL)")
        fila = llavero.execute("SELECT clave FROM secreto").fetchone()
        if fila:
            return Fernet(fila["clave"])
        if (carpeta / "resceu.db").exists():
            raise RuntimeError("Restaura la clave que corresponde a esta base.")
        clave = Fernet.generate_key()
        llavero.execute("INSERT INTO secreto VALUES(?)", (clave,))
        return Fernet(clave)
