"""Validaciones de alta del catálogo con fixtures y parámetros Pytest."""

import pytest

from app.models.kit import KitEmergencia


def test_kit_valido(kit_familiar: dict) -> None:
    assert KitEmergencia(**kit_familiar).stock == 10


@pytest.mark.parametrize("campo", ["precio", "stock"])
def test_kit_rechaza_negativos(kit_familiar: dict, campo: str) -> None:
    with pytest.raises(ValueError):
        KitEmergencia(**{**kit_familiar, campo: -1})
