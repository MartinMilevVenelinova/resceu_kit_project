"""Familias y precios de los kits del ejercicio."""

from dataclasses import dataclass
from enum import Enum


class Categoria(str, Enum):
    """Categorías que admite el catálogo."""

    FAMILIAR = "Familiar 72h"
    MEDICA = "Médico/Trauma"
    BLACKOUT = "Blackout energético"
    MOCHILA = "Mochila Go Bag"


@dataclass(frozen=True)
class KitEmergencia:
    """Artículo del inventario con precio expresado en céntimos."""

    id: str
    nombre: str
    categoria: Categoria
    descripcion: str
    precio: int
    stock: int

    def __post_init__(self) -> None:
        """Comprueba precio y existencias antes de cargar el artículo."""
        if min(self.precio, self.stock) < 0:
            raise ValueError("El precio y el stock deben ser positivos o cero.")
