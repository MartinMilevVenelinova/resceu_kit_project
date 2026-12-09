"""Cálculo de provisiones según la ERS de la práctica."""

from math import ceil

LITROS_DIA = 3
KCAL_DIA = 2000
PERSONAS_BOTIQUIN = 4
MAX_GRUPO = 999
MAX_DIAS = 365


def calcular(datos: dict) -> dict:
    """Estima las provisiones con las reglas académicas de RF-01.

    Args:
        datos: Número de adultos, niños y mayores, además de los días de autonomía.

    Returns:
        Litros de agua, kilocalorías y botiquines recomendados.

    Raises:
        ValueError: Alguna entrada es inválida o el hogar está vacío.
    """
    grupos = [datos.get(k, 0) for k in ("adultos", "ninos", "mayores")]
    dias = datos.get("dias", 3)
    if any(type(n) is not int or not 0 <= n <= MAX_GRUPO for n in grupos):
        raise ValueError("Revisa el número de personas por grupo.")
    personas = sum(grupos)
    if not personas or type(dias) is not int or not 1 <= dias <= MAX_DIAS:
        raise ValueError("Indica al menos una persona y un periodo válido.")
    return {
        "agua": personas * dias * LITROS_DIA,
        "kcal": personas * dias * KCAL_DIA,
        "botiquines": ceil(personas / PERSONAS_BOTIQUIN),
    }
