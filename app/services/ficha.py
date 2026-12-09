"""Generación de la ficha descargable de cada pedido confirmado."""

from io import BytesIO
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer

from app.models.database import conexion


def generar_ficha(ruta: Path, pedido: str) -> bytes:
    """Genera la ficha de un pedido confirmado.

    Args:
        ruta: Base que contiene el pedido.
        pedido: Identificador privado de descarga.

    Returns:
        PDF completo que se puede guardar y abrir sin conexión.

    Raises:
        LookupError: No existe un pedido con ese identificador.
    """
    with conexion(ruta) as db:
        datos = db.execute("SELECT total FROM pedidos WHERE id=?", (pedido,)).fetchone()
        if datos is None:
            raise LookupError("La ficha no existe.")
        lineas = db.execute(
            "SELECT k.nombre,l.cantidad FROM lineas l JOIN kits k ON k.id=l.kit "
            "WHERE pedido=? ORDER BY k.nombre",
            (pedido,),
        ).fetchall()
    destino = BytesIO()
    estilos = getSampleStyleSheet()
    cuerpo = [
        Paragraph("Ficha de Resiliencia · 72 horas", estilos["Title"]),
        Paragraph("rescEU-Kit · Simulación académica", estilos["Normal"]),
        Spacer(1, 16),
        Paragraph("Tu pedido", estilos["Heading2"]),
    ]
    for linea in lineas:
        texto = f"{linea['cantidad']} × {escape(linea['nombre'])}"
        cuerpo.append(Paragraph(texto, estilos["Normal"]))
    importe = f"Total simulado: {datos['total'] / 100:.2f} EUR"
    consejos = (
        "Anota un punto de encuentro y los teléfonos de contacto de tu hogar. "
        "Guarda esta ficha donde puedas consultarla sin conexión. Revisa las "
        "fechas de caducidad de los suministros y la carga de la radio."
    )
    cuerpo.extend(
        [
            Paragraph(importe, estilos["Normal"]),
            Paragraph("Plan familiar", estilos["Heading2"]),
            Paragraph(consejos, estilos["Normal"]),
        ]
    )
    SimpleDocTemplate(destino, title="Ficha de Resiliencia 72h").build(cuerpo)
    return destino.getvalue()
