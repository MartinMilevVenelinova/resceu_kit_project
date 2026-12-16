"""Tablas y catálogo inicial de la práctica."""

import json
import sqlite3
from contextlib import closing, contextmanager
from pathlib import Path
from typing import Iterator

from app.models.kit import Categoria, KitEmergencia

SEMILLA = Path(__file__).resolve().parents[1] / "static" / "kits.json"
ESQUEMA = """
CREATE TABLE IF NOT EXISTS usuarios(
    nombre TEXT PRIMARY KEY, sal BLOB NOT NULL, derivada BLOB NOT NULL
);
CREATE TABLE IF NOT EXISTS sesiones(
    huella TEXT PRIMARY KEY, usuario TEXT NOT NULL REFERENCES usuarios(nombre),
    vence INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS intentos(
    nombre TEXT PRIMARY KEY, cantidad INTEGER NOT NULL, vence INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS zonas_alerta(codigo_postal TEXT PRIMARY KEY);
CREATE TABLE IF NOT EXISTS bonos_familia(
    huella TEXT PRIMARY KEY, destino BLOB NOT NULL, vence INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS kits(
    id TEXT PRIMARY KEY, nombre TEXT NOT NULL, categoria TEXT NOT NULL,
    descripcion TEXT NOT NULL, precio INTEGER NOT NULL CHECK(precio >= 0),
    stock INTEGER NOT NULL CHECK(stock >= 0),
    bloqueado INTEGER NOT NULL DEFAULT 0 CHECK(bloqueado IN (0,1))
);
CREATE TABLE IF NOT EXISTS despachos(
    solicitud TEXT PRIMARY KEY, kit TEXT NOT NULL REFERENCES kits(id),
    cantidad INTEGER NOT NULL CHECK(cantidad > 0),
    codigo_postal TEXT NOT NULL, fecha TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS pedidos(
    id TEXT PRIMARY KEY, solicitud TEXT UNIQUE NOT NULL, huella TEXT NOT NULL,
    direccion BLOB NOT NULL, base INTEGER NOT NULL, descuento INTEGER NOT NULL,
    iva INTEGER NOT NULL, total INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS lineas(
    pedido TEXT NOT NULL REFERENCES pedidos(id), kit TEXT NOT NULL REFERENCES kits(id),
    cantidad INTEGER NOT NULL CHECK(cantidad > 0), precio INTEGER NOT NULL,
    PRIMARY KEY(pedido, kit)
);
"""


@contextmanager
def conexion(ruta: Path) -> Iterator[sqlite3.Connection]:
    """Abre SQLite y cierra la conexión al salir del bloque.

    Args:
        ruta: Archivo SQLite local.

    Yields:
        Conexión con confirmación o reversión automática al salir del contexto.
    """
    with closing(sqlite3.connect(ruta)) as db:
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA foreign_keys = ON")
        with db:
            yield db


def inicializar(ruta: Path) -> None:
    """Prepara el almacén sin reponer el stock ya vendido.

    Args:
        ruta: Destino del esquema y de los cuatro artículos de muestra.
    """
    ruta.parent.mkdir(parents=True, exist_ok=True)
    with conexion(ruta) as db:
        db.executescript(ESQUEMA)
        # Migración aditiva para conservar los recibos anteriores a las cuentas.
        db.execute("BEGIN IMMEDIATE")
        for tabla in ("pedidos", "bonos_familia"):
            columnas = db.execute(f"PRAGMA table_info({tabla})")
            if "usuario" not in {fila["name"] for fila in columnas}:
                db.execute(
                    f"ALTER TABLE {tabla} ADD COLUMN usuario TEXT "
                    "REFERENCES usuarios(nombre)"
                )
            db.execute(
                f"CREATE INDEX IF NOT EXISTS {tabla}_usuario ON {tabla}(usuario)"
            )
        for datos in json.loads(SEMILLA.read_text(encoding="utf-8-sig")):
            kit = KitEmergencia(**{**datos, "categoria": Categoria(datos["categoria"])})
            db.execute(
                "INSERT OR IGNORE INTO kits(id,nombre,categoria,descripcion,"
                "precio,stock) VALUES(?,?,?,?,?,?)",
                (
                    kit.id,
                    kit.nombre,
                    kit.categoria,
                    kit.descripcion,
                    kit.precio,
                    kit.stock,
                ),
            )
