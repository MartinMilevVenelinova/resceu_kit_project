"""Excepciones de negocio que la vista puede traducir a mensajes de usuario."""

from http import HTTPStatus


class RescEUError(ValueError):
    """Base de los rechazos previstos durante la simulación."""

    status = HTTPStatus.BAD_REQUEST


class StockAgotadoError(RescEUError):
    """La cantidad pedida supera las existencias civiles disponibles."""

    status = HTTPStatus.CONFLICT


class AlertaCatastrofeActivaError(RescEUError):
    """Protección Civil ha bloqueado la venta individual del kit seleccionado."""

    status = HTTPStatus.LOCKED


class DatosContactoInvalidosError(RescEUError):
    """La dirección ficticia no cumple las reglas del formulario."""


class PagoRechazadoError(RescEUError):
    """La pasarela simulada ha denegado la autorización."""

    status = HTTPStatus.CONFLICT


class AccesoError(RescEUError):
    """El navegador necesita iniciar sesión."""

    status = HTTPStatus.UNAUTHORIZED


class DemasiadosIntentosError(RescEUError):
    """Se ha alcanzado el límite temporal de intentos."""

    status = HTTPStatus.TOO_MANY_REQUESTS
