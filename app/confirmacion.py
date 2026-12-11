"""Vista del recibo de una compra simulada."""

from html import escape
from pathlib import Path
from string import Template

from app.services.ficha import leer_resumen

PLANTILLA = Path(__file__).parent / "templates" / "confirmacion.html"


def _euros(centimos: int) -> str:
    return f"{centimos / 100:.2f} €".replace(".", ",")


def mostrar_confirmacion(ruta: Path, pedido: str) -> bytes:
    """Presenta las líneas y el desglose de la misma compra que figura en el PDF."""
    importes, lineas = leer_resumen(ruta, pedido)
    filas = []
    for linea in lineas:
        precio, cantidad = linea["precio"], linea["cantidad"]
        filas.append(
            f'<tr><th scope="row">{escape(linea["nombre"])}</th><td>{cantidad}</td>'
            f"<td>{_euros(precio)}</td><td>{_euros(precio * cantidad)}</td></tr>"
        )
    return (
        Template(PLANTILLA.read_text(encoding="utf-8"))
        .substitute(
            pedido=escape(pedido),
            filas="".join(filas),
            base=_euros(importes["base"]),
            descuento=_euros(-importes["descuento"]),
            iva=_euros(importes["iva"]),
            total=_euros(importes["total"]),
        )
        .encode()
    )
