"""Cálculo de provisiones según la ERS de la práctica."""

from math import ceil

LITROS_DIA = 3
KCAL_ADULTO = 2000
KCAL_NINO = 1600
KCAL_MAYOR = 1800
LITROS_MASCOTA = 1.5
EXTRA_LACTANTE = 1
PERSONAS_BOTIQUIN = 4
MAX_GRUPO = 999
MAX_DIAS = 365


def calcular(datos: dict) -> dict:
    """Estima las provisiones con las reglas académicas de RF-01.

    Args:
        datos: Adultos, niños, mayores y días. Con «perfiles» se aplica
            el reparto por edades del Día 4. Mascotas y lactantes añaden agua.

    Returns:
        Litros de agua, kilocalorías y botiquines recomendados.

    Raises:
        ValueError: Alguna entrada es inválida o el hogar está vacío.
    """
    grupos = [
        datos.get(k, 0)
        for k in ("adultos", "ninos", "mayores", "mascotas", "lactantes")
    ]
    dias = datos.get("dias", 3)
    if any(type(n) is not int or not 0 <= n <= MAX_GRUPO for n in grupos):
        raise ValueError("Revisa el número de personas por grupo.")
    adultos, ninos, mayores, mascotas, lactantes = grupos
    if lactantes > ninos:
        raise ValueError("Incluye a los lactantes en el número de niños.")
    personas = adultos + ninos + mayores
    if not personas or type(dias) is not int or not 1 <= dias <= MAX_DIAS:
        raise ValueError("Indica al menos una persona y un periodo válido.")
    perfiles = datos.get("perfiles", bool(mascotas or lactantes))
    if type(perfiles) is not bool:
        raise ValueError("Indica si quieres el cálculo por edades.")
    kcal_dia = personas * KCAL_ADULTO
    if perfiles:
        kcal_dia = adultos * KCAL_ADULTO + ninos * KCAL_NINO + mayores * KCAL_MAYOR
    return {
        "agua": dias
        * (
            personas * LITROS_DIA
            + mascotas * LITROS_MASCOTA
            + lactantes * EXTRA_LACTANTE
        ),
        "kcal": dias * kcal_dia,
        "botiquines": ceil(personas / PERSONAS_BOTIQUIN),
    }
