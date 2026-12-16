"""Lectura del catálogo y reserva de kits para Protección Civil."""

from pathlib import Path
from uuid import UUID

from app.exceptions.errores_resceu import StockAgotadoError
from app.models.database import conexion


def validar_zona(codigo: object) -> str:
    """Valida un código postal de cinco dígitos para la simulación."""
    if not isinstance(codigo, str) or not (
        len(codigo) == 5 and codigo.isascii() and codigo.isdecimal()
    ):
        raise ValueError("Indica un código postal de cinco cifras.")
    return codigo


def actualizar_zona(ruta: Path, codigo: object, activa: object) -> None:
    """Actualiza el bloqueo de entregas en el código postal indicado."""
    zona = validar_zona(codigo)
    if type(activa) is not bool:
        raise ValueError("Indica si la alerta está activa.")
    with conexion(ruta) as db:
        if activa:
            db.execute("INSERT OR IGNORE INTO zonas_alerta VALUES(?)", (zona,))
        else:
            db.execute("DELETE FROM zonas_alerta WHERE codigo_postal=?", (zona,))


def catalogo(ruta: Path, categoria: str = "") -> list[dict]:
    """Consulta el catálogo público.

    Args:
        ruta: Base de inventario.
        categoria: Categoría exacta o cadena vacía para consultar todas.

    Returns:
        Artículos con precio en céntimos y stock disponible para venta individual.
    """
    with conexion(ruta) as db:
        filas = db.execute(
            "SELECT id,nombre,categoria,descripcion,precio,bloqueado,"
            "CASE WHEN bloqueado THEN 0 ELSE stock END AS stock "
            "FROM kits WHERE ? = '' OR categoria = ? ORDER BY rowid",
            (categoria, categoria),
        )
        return [dict(fila) for fila in filas]


def activar_alerta(ruta: Path, kit: str, activa: bool) -> None:
    """Reserva o libera existencias para Protección Civil.

    Args:
        ruta: Base de inventario.
        kit: Identificador de un kit del catálogo.
        activa: True para bloquear la venta civil y False para liberarla.

    Raises:
        ValueError: La selección o el indicador de alerta son inválidos.
    """
    if not isinstance(kit, str):
        raise ValueError("Identificador de kit inválido.")
    if type(activa) is not bool:
        raise ValueError("Indica si la alerta está activa.")
    with conexion(ruta) as db:
        cambio = db.execute(
            "UPDATE kits SET bloqueado=? WHERE id=?",
            (activa, kit),
        )
        if not cambio.rowcount:
            raise ValueError("Selecciona un kit del catálogo.")


def inventario(ruta: Path) -> dict:
    """Lee en una misma instantánea el almacén, las zonas y los últimos envíos."""
    with conexion(ruta) as db:
        db.execute("BEGIN")
        kits = db.execute(
            "SELECT id, nombre, stock, bloqueado FROM kits ORDER BY rowid"
        ).fetchall()
        zonas = db.execute(
            "SELECT codigo_postal FROM zonas_alerta ORDER BY codigo_postal"
        ).fetchall()
        envios = db.execute(
            "SELECT nombre, cantidad, codigo_postal, fecha FROM despachos d "
            "JOIN kits k ON d.kit=k.id ORDER BY d.rowid DESC LIMIT 10"
        ).fetchall()
    return {
        "kits": [dict(k) for k in kits],
        "zonas": [z[0] for z in zonas],
        "despachos": [dict(e) for e in envios],
    }


def despachar(ruta: Path, datos: dict) -> None:
    """Registra una salida prioritaria simulada desde las reservas de Protección Civil.

    Args:
        ruta: Base de inventario compartida con la tienda.
        datos: Solicitud única, kit, cantidad y código postal de destino.

    Raises:
        ValueError: Datos inválidos, kit sin reservar o identificador reutilizado.
        StockAgotadoError: No quedan suficientes unidades reservadas.
    """
    try:
        solicitud = str(UUID(str(datos.get("solicitud"))))
    except ValueError as exc:
        raise ValueError("Identificador de envío inválido.") from exc
    zona = validar_zona(datos.get("codigo_postal"))
    kit, cantidad = datos.get("kit"), datos.get("cantidad")
    if not isinstance(kit, str) or type(cantidad) is not int or cantidad < 1:
        raise ValueError("Selecciona un kit y una cantidad entera positiva.")
    with conexion(ruta) as db:
        db.execute("BEGIN IMMEDIATE")
        anterior = db.execute(
            "SELECT kit, cantidad, codigo_postal FROM despachos WHERE solicitud=?",
            (solicitud,),
        ).fetchone()
        if anterior:
            if tuple(anterior) != (kit, cantidad, zona):
                raise ValueError("La referencia ya pertenece a otro envío.")
            return
        fila = db.execute(
            "SELECT stock, bloqueado FROM kits WHERE id=?", (kit,)
        ).fetchone()
        if not fila or not fila["bloqueado"]:
            raise ValueError("Primero reserva el kit para Protección Civil.")
        if cantidad > fila["stock"]:
            raise StockAgotadoError("Unidades reservadas insuficientes.")
        db.execute("UPDATE kits SET stock=stock-? WHERE id=?", (cantidad, kit))
        db.execute(
            "INSERT INTO despachos(solicitud,kit,cantidad,codigo_postal) "
            "VALUES(?,?,?,?)",
            (solicitud, kit, cantidad, zona),
        )
