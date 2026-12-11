"""Generación de la ficha descargable de cada pedido confirmado."""

from io import BytesIO
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from app.models.database import conexion


def leer_resumen(ruta: Path, pedido: str) -> tuple[dict, list[dict]]:
    """Lee los importes y precios registrados al confirmar el pedido."""
    with conexion(ruta) as db:
        datos = db.execute(
            "SELECT base, descuento, iva, total FROM pedidos WHERE id=?", (pedido,)
        ).fetchone()
        if datos is None:
            raise LookupError("La ficha no existe.")
        lineas = db.execute(
            "SELECT k.nombre,l.cantidad,l.precio FROM lineas l "
            "JOIN kits k ON k.id=l.kit "
            "WHERE pedido=? ORDER BY k.nombre",
            (pedido,),
        ).fetchall()
    return dict(datos), [dict(linea) for linea in lineas]


def generar_ficha(ruta: Path, pedido: str) -> bytes:
    """Genera la factura y la ficha PDF a partir del pedido confirmado."""
    datos, lineas = leer_resumen(ruta, pedido)
    destino = BytesIO()
    estilos = getSampleStyleSheet()
    cuerpo = [
        Paragraph("Ficha de Resiliencia · 72 horas", estilos["Title"]),
        Paragraph("rescEU-Kit · Simulación académica", estilos["Normal"]),
        Spacer(1, 16),
        Paragraph("Factura de prueba", estilos["Heading2"]),
        Paragraph(f"Referencia: {escape(pedido)}", estilos["Normal"]),
        Spacer(1, 12),
    ]

    def euros(centimos: int) -> str:
        return f"{centimos / 100:.2f} EUR".replace(".", ",")

    filas = [["Artículo", "Uds.", "P. unitario", "Importe"]]
    for linea in lineas:
        cantidad, precio = linea["cantidad"], linea["precio"]
        filas.append(
            [linea["nombre"], cantidad, euros(precio), euros(cantidad * precio)]
        )
    for etiqueta, valor in [
        ("Subtotal", datos["base"]),
        ("Descuento", -datos["descuento"]),
        ("IVA (21 %)", datos["iva"]),
        ("Total", datos["total"]),
    ]:
        filas.append(["", "", etiqueta, euros(valor)])
    tabla = Table(filas, hAlign="LEFT", repeatRows=1)
    tabla.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#20221e")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("ALIGN", (1, 1), (-1, -1), "RIGHT"),
                ("BACKGROUND", (0, -1), (-1, -1), colors.HexColor("#f8ce74")),
                ("FONTNAME", (0, -1), (-1, -1), "Helvetica-Bold"),
                ("TOPPADDING", (0, 0), (-1, -1), 7),
            ]
        )
    )
    cuerpo.append(tabla)
    consejos = (
        "Anota un punto de encuentro y los teléfonos de contacto de tu hogar. "
        "Guarda esta ficha donde puedas consultarla sin conexión. Revisa las "
        "fechas de caducidad de los suministros y la carga de la radio."
    )
    cuerpo.extend(
        [
            Paragraph("Plan familiar", estilos["Heading2"]),
            Paragraph(consejos, estilos["Normal"]),
        ]
    )
    SimpleDocTemplate(destino, title="Ficha de Resiliencia 72h").build(cuerpo)
    return destino.getvalue()
