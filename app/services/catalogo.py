"""Lectura del catálogo y reserva de kits médicos para Protección Civil."""

from pathlib import Path

from app.models.database import conexion
from app.models.kit import Categoria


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
        kit: Identificador de un kit médico.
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
            "UPDATE kits SET bloqueado=? WHERE id=? AND categoria=?",
            (activa, kit, Categoria.MEDICA),
        )
        if not cambio.rowcount:
            raise ValueError("Selecciona un kit de la categoría Médico/Trauma.")
