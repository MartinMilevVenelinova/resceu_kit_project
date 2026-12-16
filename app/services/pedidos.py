"""Reglas de compra y registro atómico del pedido simulado."""

import hashlib
import json
import sqlite3
from pathlib import Path
from uuid import UUID, uuid4

from cryptography.fernet import Fernet

from app.exceptions.errores_resceu import (
    AlertaCatastrofeActivaError,
    DatosContactoInvalidosError,
    PagoRechazadoError,
    StockAgotadoError,
)
from app.models.database import conexion
from app.services.bonos import comprobar
from app.services.catalogo import validar_zona

IVA = 21
DESCUENTO_FAMILIA = 15
POR_CIENTO = 100
MIN_DIRECCION = 5
MAX_DIRECCION = 160


def importes(base: int, familia: bool) -> tuple[int, int, int]:
    """Calcula el total del ejercicio con redondeo comercial en céntimos.

    Args:
        base: Suma de los importes de las líneas antes de impuestos.
        familia: Indica si corresponde el descuento de la práctica.

    Returns:
        Descuento, IVA sobre la base descontada y total final.
    """
    mitad = POR_CIENTO // 2
    descuento = (base * DESCUENTO_FAMILIA + mitad) // POR_CIENTO if familia else 0
    neto = base - descuento
    iva = (neto * IVA + mitad) // POR_CIENTO
    return descuento, iva, neto + iva


def _validar(datos: dict) -> tuple[str, dict, bool, str]:
    lineas = datos.get("lineas")
    if not isinstance(lineas, dict) or not lineas:
        raise ValueError("Añade al menos un kit.")
    for cantidad in lineas.values():
        if type(cantidad) is not int or cantidad <= 0:
            raise ValueError("La cantidad debe ser un entero superior a cero.")
    direccion = datos.get("direccion")
    if not isinstance(direccion, str):
        raise DatosContactoInvalidosError("Introduce una dirección de entrega.")
    direccion = direccion.strip()
    if not MIN_DIRECCION <= len(direccion) <= MAX_DIRECCION:
        raise DatosContactoInvalidosError(
            "La dirección debe tener entre 5 y 160 caracteres."
        )
    familia = datos.get("familia", False)
    if type(familia) is not bool:
        raise ValueError("El descuento debe estar marcado o desmarcado.")
    try:
        solicitud = str(UUID(str(datos.get("solicitud"))))
    except ValueError as exc:
        raise ValueError("Identificador de compra inválido.") from exc
    return solicitud, lineas, familia, direccion


def _reservar(db: sqlite3.Connection, lineas: dict) -> list[tuple]:
    detalle = []
    for kit, cantidad in lineas.items():
        fila = db.execute("SELECT * FROM kits WHERE id=?", (kit,)).fetchone()
        if fila is None:
            raise ValueError("El kit seleccionado no existe.")
        if fila["bloqueado"]:
            raise AlertaCatastrofeActivaError("Kit reservado por Alerta Roja.")
        if cantidad > fila["stock"]:
            raise StockAgotadoError("Stock insuficiente para " + fila["nombre"] + ".")
        db.execute("UPDATE kits SET stock=stock-? WHERE id=?", (cantidad, kit))
        detalle.append((kit, cantidad, fila["precio"]))
    return detalle


def procesar_compra(ruta: Path, cifrado: Fernet, datos: dict, usuario: str) -> dict:
    """Confirma un carrito completo y evita el doble descuento por reintento.

    Args:
        ruta: Base SQLite del proyecto.
        cifrado: Clave local para proteger la dirección.
        usuario: Cuenta autenticada por el servidor.
        datos: Solicitud, líneas, indicador de descuento y dirección ficticia.

    Returns:
        Identificador del pedido, total en céntimos y enlace de descarga.

    Raises:
        RescEUError: Rechazo de pago, dirección inválida, alerta o falta de stock.
        ValueError: Carrito inválido o reintento con otros datos.
    """
    solicitud, lineas, familia, direccion = _validar(datos)
    # La dirección se compara descifrada en un reintento; su hash no se almacena.
    pago = datos.get("pago", "aceptado")
    if pago != "aceptado":
        raise PagoRechazadoError("Pago simulado rechazado.")
    zona = datos.get("codigo_postal")
    identidad = [lineas, familia]
    if zona is not None:
        identidad.append(validar_zona(zona))
    canon = json.dumps(identidad, sort_keys=True).encode()
    huella = hashlib.sha256(canon).hexdigest()
    with conexion(ruta) as db:
        db.execute("BEGIN IMMEDIATE")
        anterior = db.execute(
            "SELECT * FROM pedidos WHERE solicitud=?", (solicitud,)
        ).fetchone()
        if anterior:
            misma = cifrado.decrypt(anterior["direccion"]).decode() == direccion
            if (
                anterior["usuario"] != usuario
                or anterior["huella"] != huella
                or not misma
            ):
                raise ValueError("La solicitud ya corresponde a otro carrito.")
            pedido, total = anterior["id"], anterior["total"]
        else:
            if db.execute(
                "SELECT 1 FROM zonas_alerta WHERE codigo_postal=? OR ? IS NULL",
                (zona, zona),
            ).fetchone():
                raise AlertaCatastrofeActivaError(
                    "Alerta Roja de prueba. Verifica el código postal de entrega."
                )
            if familia:
                bono = comprobar(db, cifrado, datos, usuario)
                db.execute("DELETE FROM bonos_familia WHERE huella=?", (bono,))
            detalle = _reservar(db, lineas)
            base = sum(cantidad * precio for _, cantidad, precio in detalle)
            descuento, iva, total = importes(base, familia)
            pedido = uuid4().hex
            db.execute(
                "INSERT INTO pedidos(id,solicitud,huella,direccion,base,"
                "descuento,iva,total,usuario) VALUES(?,?,?,?,?,?,?,?,?)",
                (
                    pedido,
                    solicitud,
                    huella,
                    cifrado.encrypt(direccion.encode()),
                    base,
                    descuento,
                    iva,
                    total,
                    usuario,
                ),
            )
            db.executemany(
                "INSERT INTO lineas VALUES(?,?,?,?)",
                [(pedido, *item) for item in detalle],
            )
    return {"pedido": pedido, "total": total, "ficha": "/ficha/" + pedido}
