"""Generación de la ficha descargable de cada pedido confirmado."""

from io import BytesIO
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import (
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
    PageBreak,
)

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
        """Formatea importes en céntimos para la factura impresa."""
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
    tabla = Table(filas, colWidths=[178, 52, 105, 105], hAlign="LEFT", repeatRows=1)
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

    cuerpo.extend(
        [
            Spacer(1, 24),
            Paragraph(
                "Compra simulada · Precios unitarios sin IVA.", estilos["Normal"]
            ),
            Paragraph(
                "La segunda página contiene el plan familiar para imprimir.",
                estilos["Normal"],
            ),
            PageBreak(),
        ]
    )
    titulo = ParagraphStyle(
        "Encabezado",
        parent=estilos["Heading2"],
        textColor=colors.HexColor("#283d34"),
        spaceBefore=14,
        spaceAfter=5,
    )
    texto = ParagraphStyle("Lectura", parent=estilos["Normal"], fontSize=11, leading=15)
    cuerpo.extend(
        [
            Paragraph("Plan familiar · 72 horas", estilos["Title"]),
            Paragraph(
                "Completa esta hoja a mano y guarda una copia con tus suministros.",
                texto,
            ),
            Paragraph("1. Prepara la reserva", titulo),
            Paragraph(
                "Reúne agua potable y comida que pueda tomarse sin cocinar. "
                "Revisa la medicación y la comida para bebés y mascotas. "
                "Marca lo que ya tienes y completa lo que falte.",
                texto,
            ),
            Spacer(1, 9),
        ]
    )
    lista = Table(
        [
            ["[  ] Agua y alimentos", "[  ] Botiquín y medicación"],
            ["[  ] Radio, linterna y pilas", "[  ] Teléfono y batería externa"],
            ["[  ] Ropa de abrigo y manta", "[  ] Copias de documentos y llaves"],
        ],
        colWidths=[220, 220],
        hAlign="LEFT",
        rowHeights=24,
    )
    lista.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#eff2eb")),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ]
        )
    )
    cuerpo.extend(
        [
            lista,
            Paragraph("2. Acordad cómo comunicaros", titulo),
            Paragraph(
                "Anota teléfonos en papel. Escucha los avisos oficiales por radio. "
                "Si hay una emergencia en la Unión Europea, llama al <b>112</b>.",
                texto,
            ),
            Spacer(1, 10),
            Paragraph(
                "Contacto y teléfono __________________________________________", texto
            ),
            Spacer(1, 10),
            Paragraph(
                "Punto de encuentro __________________________________________", texto
            ),
            Paragraph("3. Si hay una alerta", titulo),
            Paragraph(
                "Sigue las instrucciones de las autoridades sobre permanecer en casa "
                "o evacuar. Mantén la mochila accesible. Si debes salir, lleva la "
                "documentación y los artículos esenciales de tu hogar.",
                texto,
            ),
            Paragraph("4. Mantén el kit al día", titulo),
            Paragraph(
                "Revisa caducidades, baterías y el funcionamiento "
                "de la radio y la linterna. Repón lo que hayas utilizado.",
                texto,
            ),
            Spacer(1, 12),
            Paragraph(
                "Próxima revisión ____________________________________________", texto
            ),
            Spacer(1, 20),
            Paragraph(
                'Fuentes: <a color="#245942" href="https://www.georisques.gouv.fr/'
                'me-preparer-me-proteger/mon-kit-durgence-72h">'
                "Géorisques · Kit de 72 h</a> | "
                '<a color="#245942" href="https://europa.eu/youreurope/'
                'citizens/travel/security-and-emergencies/emergency/index_es.htm">'
                "Your Europe · Emergencias</a>",
                estilos["Normal"],
            ),
        ]
    )
    SimpleDocTemplate(destino, title="Ficha de Resiliencia 72h").build(cuerpo)
    return destino.getvalue()
