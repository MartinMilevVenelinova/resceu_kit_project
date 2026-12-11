"""Datos del catálogo reutilizados en pruebas de validación con Pytest."""

import pytest

from app.models.kit import Categoria


@pytest.fixture
def kit_familiar() -> dict:
    """Devuelve los campos de un kit válido sin acceder al inventario real."""
    return dict(
        id="prueba",
        nombre="Kit de prueba",
        categoria=Categoria.FAMILIAR,
        descripcion="Datos sintéticos",
        precio=12000,
        stock=10,
    )
