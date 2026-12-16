"""Presentación HTTP local. Las reglas de compra residen en los servicios."""

import json
import secrets
from http import HTTPStatus
from pathlib import Path
from urllib.parse import parse_qs
from wsgiref.simple_server import WSGIRequestHandler, make_server
from wsgiref.types import StartResponse, WSGIEnvironment

from app.confirmacion import mostrar_confirmacion
from app.exceptions.errores_resceu import AccesoError, RescEUError
from app.models.database import conexion, inicializar
from app.services import cuentas
from app.services.bonos import comprobar, emitir
from app.services.calculadora import calcular
from app.services.catalogo import (
    activar_alerta,
    actualizar_zona,
    catalogo,
    despachar,
    inventario,
)
from app.services.ficha import generar_ficha
from app.services.pedidos import procesar_compra
from app.services.privacidad import cargar_clave
from app.utils.auditoria import LOGGER, configurar_logger

APP = Path(__file__).resolve().parent
PORT = 8000
MAX_BODY = 16384
HTML = "text/html; charset=utf-8"
JSON = "application/json; charset=utf-8"
ASSETS = {
    "/": ("templates/index.html", HTML),
    "/admin": ("templates/admin.html", HTML),
    "/static/styles.css": ("static/styles.css", "text/css; charset=utf-8"),
    "/static/js/interfaz.js": ("static/js/interfaz.js", "text/javascript"),
    "/static/js/calculadora.js": ("static/js/calculadora.js", "text/javascript"),
    "/static/js/contraste.js": ("static/js/contraste.js", "text/javascript"),
    "/static/js/cuenta.js": ("static/js/cuenta.js", "text/javascript"),
    "/static/js/admin.js": ("static/js/admin.js", "text/javascript"),
}
for kit in ("familiar", "medico", "blackout", "mochila"):
    ASSETS[f"/static/{kit}.jpg"] = (f"static/{kit}.jpg", "image/jpeg")
Respuesta = tuple[HTTPStatus, str, bytes]


def _json(datos: object, status: HTTPStatus = HTTPStatus.OK) -> Respuesta:
    return status, JSON, json.dumps(datos, ensure_ascii=False).encode()


def _leer(env: WSGIEnvironment) -> dict:
    if env.get("CONTENT_TYPE", "").split(";")[0] != "application/json":
        raise ValueError("El contenido debe ser JSON.")
    longitud = int(env.get("CONTENT_LENGTH") or 0)
    if not 0 < longitud <= MAX_BODY:
        raise ValueError("Tamaño de solicitud inválido.")
    valor = json.loads(env["wsgi.input"].read(longitud))
    if not isinstance(valor, dict):
        raise ValueError("Se esperaba un objeto JSON.")
    return valor


class Aplicacion:
    """Conecta las vistas del ejercicio con una base y una clave locales."""

    def __init__(
        self, instancia: Path, clave_admin: str, dominio_publico: str = ""
    ) -> None:
        """Prepara el almacén local sin reiniciar el stock existente."""
        self.cifrado = cargar_clave(instancia)
        self.ruta = instancia / "resceu.db"
        self.clave_admin = clave_admin
        self.dominio_publico = dominio_publico.lower()
        inicializar(self.ruta)

    def _get(self, ruta: str, env: WSGIEnvironment) -> Respuesta:
        if ruta in ASSETS:
            archivo, mime = ASSETS[ruta]
            return HTTPStatus.OK, mime, (APP / archivo).read_bytes()
        if ruta == "/api/kits":
            categoria = parse_qs(env.get("QUERY_STRING", "")).get("categoria", [""])[0]
            return _json(catalogo(self.ruta, categoria))
        if ruta == "/api/sesion":
            return _json(cuentas.perfil(self.ruta, self._usuario(env)))
        if ruta.startswith(("/ficha/", "/pedido/")):
            cuentas.autorizar_recibo(
                self.ruta, ruta.split("/", 2)[2], self._usuario(env)
            )
        if ruta.startswith("/ficha/"):
            pdf = generar_ficha(self.ruta, ruta.removeprefix("/ficha/"))
            return HTTPStatus.OK, "application/pdf", pdf
        if ruta.startswith("/pedido/"):
            return (
                HTTPStatus.OK,
                HTML,
                mostrar_confirmacion(self.ruta, ruta.removeprefix("/pedido/")),
            )
        return _json({"error": "Ruta desconocida."}, HTTPStatus.NOT_FOUND)

    def _usuario(self, env: WSGIEnvironment) -> str | None:
        return cuentas.identificar(
            self.ruta, cuentas.huella(env.get("HTTP_COOKIE", ""))
        )

    def _cuenta(
        self,
        ruta: str,
        env: WSGIEnvironment,
        datos: dict,
        headers: list[tuple[str, str]],
    ) -> Respuesta:
        previa = cuentas.huella(env.get("HTTP_COOKIE", ""))
        if ruta == "/api/salir":
            cuentas.salir(self.ruta, previa)
            usuario, token = None, ""
        else:
            usuario, token = cuentas.acceder(
                self.ruta, datos, ruta == "/api/registro", previa
            )
        headers.append(
            ("Set-Cookie", cuentas.cookie(token, bool(self.dominio_publico)))
        )
        return _json(cuentas.perfil(self.ruta, usuario))

    def _comprar(self, ruta: str, env: WSGIEnvironment, datos: dict) -> Respuesta:
        usuario = self._usuario(env)
        if not usuario or datos.get("usuario", usuario) != usuario:
            raise AccesoError("La sesión ha cambiado. Vuelve a iniciar sesión.")
        if ruta == "/api/bonos/comprobar":
            with conexion(self.ruta) as db:
                comprobar(db, self.cifrado, datos, usuario)
            return _json({"valido": True})
        recibo = procesar_compra(self.ruta, self.cifrado, datos, usuario)
        LOGGER.info("Compra confirmada. Total en céntimos: %d", recibo["total"])
        return _json(recibo)

    def _post(
        self, ruta: str, env: WSGIEnvironment, headers: list[tuple[str, str]]
    ) -> Respuesta:
        origen = env.get("HTTP_ORIGIN")
        host = env.get("HTTP_HOST", "").lower()
        esquema = "https" if self.dominio_publico else "http"
        if origen and origen != f"{esquema}://{host}":
            return _json({"error": "Origen no autorizado."}, HTTPStatus.FORBIDDEN)
        datos = _leer(env)
        if ruta == "/api/calcular":
            return _json(calcular(datos))
        if ruta in {"/api/registro", "/api/login", "/api/salir"}:
            return self._cuenta(ruta, env, datos, headers)
        if ruta in {"/api/pedidos", "/api/checkout", "/api/bonos/comprobar"}:
            return self._comprar(ruta, env, datos)
        if ruta in {
            "/api/alerta",
            "/api/bonos/emitir",
            "/api/inventario",
            "/api/despachos",
        }:
            token = env.get("HTTP_AUTHORIZATION", "")
            if not secrets.compare_digest(
                token.encode(), ("Bearer " + self.clave_admin).encode()
            ):
                return _json({"error": "Clave incorrecta."}, HTTPStatus.FORBIDDEN)
            return self._gestionar(ruta, datos)
        return _json({"error": "Ruta desconocida."}, HTTPStatus.NOT_FOUND)

    def _gestionar(self, ruta: str, datos: dict) -> Respuesta:
        if ruta == "/api/inventario":
            return _json(inventario(self.ruta))
        if ruta == "/api/despachos":
            despachar(self.ruta, datos)
            LOGGER.info("Despacho prioritario de prueba confirmado.")
            return _json({"ok": True})
        if ruta == "/api/bonos/emitir":
            if datos.get("revisado") is not True:
                raise ValueError("Confirma la revisión del título ficticio vigente.")
            codigo = emitir(
                self.ruta, self.cifrado, datos.get("direccion"), datos.get("usuario")
            )
            return _json({"bono": codigo})
        if "codigo_postal" in datos:
            actualizar_zona(self.ruta, datos["codigo_postal"], datos.get("activa"))
        else:
            activar_alerta(self.ruta, datos.get("kit", ""), datos.get("activa"))
        LOGGER.info("Actualización de Alerta Roja. Activa: %s", datos["activa"])
        return _json({"ok": True})

    def __call__(self, env: WSGIEnvironment, start: StartResponse) -> list[bytes]:
        """Devuelve una respuesta HTTP con un mensaje comprensible ante errores."""
        headers = []
        ruta = env["PATH_INFO"]
        try:
            host = env.get("HTTP_HOST", "").lower()
            permitido = (
                host == self.dominio_publico
                if self.dominio_publico
                else host.partition(":")[0] in {"localhost", "127.0.0.1"}
            )
            if not permitido:
                resultado = _json(
                    {"error": "Host no autorizado."}, HTTPStatus.FORBIDDEN
                )
            elif env["REQUEST_METHOD"] == "GET":
                resultado = self._get(ruta, env)
            elif env["REQUEST_METHOD"] == "POST":
                resultado = self._post(ruta, env, headers)
            else:
                resultado = _json(
                    {"error": "Método inválido."}, HTTPStatus.METHOD_NOT_ALLOWED
                )
        except RescEUError as exc:
            LOGGER.warning("Operación rechazada: %s", type(exc).__name__)
            resultado = _json({"error": str(exc)}, exc.status)
        except ValueError as exc:
            resultado = _json({"error": str(exc)}, HTTPStatus.BAD_REQUEST)
        except LookupError:
            resultado = _json({"error": "Recurso desconocido."}, HTTPStatus.NOT_FOUND)
        except Exception:
            LOGGER.exception("Error interno de la aplicación")
            resultado = _json(
                {"error": "Error interno."}, HTTPStatus.INTERNAL_SERVER_ERROR
            )
        status, mime, body = resultado
        headers += [
            ("X-Frame-Options", "DENY"),
            ("Content-Type", mime),
            ("Content-Length", str(len(body))),
            ("Cache-Control", "no-store"),
            ("Referrer-Policy", "no-referrer"),
            ("X-Content-Type-Options", "nosniff"),
        ]
        if mime == "application/pdf":
            nombre = 'attachment; filename="ficha-resiliencia.pdf"'
            headers.append(("Content-Disposition", nombre))
        start(f"{status.value} {status.phrase}", headers)
        return [body]


class AccesoLocal(WSGIRequestHandler):
    """Omite parámetros y enlaces privados de los registros de acceso."""

    def log_request(self, code: str | int = "-", size: str | int = "-") -> None:
        """Registra solo método y estado, sin credenciales ni enlaces a fichas."""
        LOGGER.debug("Respuesta HTTP: %s %s", self.command, code)


def main() -> None:
    """Inicia el servidor y muestra la clave temporal del panel local."""
    configurar_logger(APP.parent / "logs")
    clave = secrets.token_urlsafe(24)
    app = Aplicacion(APP.parent / "instance", clave)
    with make_server("127.0.0.1", PORT, app, handler_class=AccesoLocal) as server:
        print(f"Web: http://127.0.0.1:{PORT} · Panel: /admin", flush=True)
        print(f"Clave temporal del panel: {clave}", flush=True)
        server.serve_forever()
