"""Presentación HTTP local. Las reglas de compra residen en los servicios."""

import json
import logging
import secrets
from http import HTTPStatus
from pathlib import Path
from urllib.parse import parse_qs
from wsgiref.simple_server import make_server
from wsgiref.types import StartResponse, WSGIEnvironment

from app.models.database import inicializar
from app.services.calculadora import calcular
from app.services.catalogo import activar_alerta, catalogo
from app.services.ficha import generar_ficha
from app.services.pedidos import procesar_compra
from app.services.privacidad import cargar_clave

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
    "/static/js/admin.js": ("static/js/admin.js", "text/javascript"),
}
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

    def __init__(self, instancia: Path, clave_admin: str) -> None:
        """Prepara el almacén local sin reiniciar el stock existente."""
        self.cifrado = cargar_clave(instancia)
        self.ruta = instancia / "resceu.db"
        self.clave_admin = clave_admin
        inicializar(self.ruta)

    def _get(self, ruta: str, env: WSGIEnvironment) -> Respuesta:
        if ruta in ASSETS:
            archivo, mime = ASSETS[ruta]
            return HTTPStatus.OK, mime, (APP / archivo).read_bytes()
        if ruta == "/api/kits":
            categoria = parse_qs(env.get("QUERY_STRING", "")).get("categoria", [""])[0]
            return _json(catalogo(self.ruta, categoria))
        if ruta.startswith("/ficha/"):
            pdf = generar_ficha(self.ruta, ruta.removeprefix("/ficha/"))
            return HTTPStatus.OK, "application/pdf", pdf
        return _json({"error": "Ruta desconocida."}, HTTPStatus.NOT_FOUND)

    def _post(self, ruta: str, env: WSGIEnvironment) -> Respuesta:
        origen = env.get("HTTP_ORIGIN")
        if origen and origen != "http://" + env.get("HTTP_HOST", ""):
            return _json({"error": "Origen no autorizado."}, HTTPStatus.FORBIDDEN)
        datos = _leer(env)
        if ruta == "/api/calcular":
            return _json(calcular(datos))
        if ruta == "/api/pedidos":
            return _json(procesar_compra(self.ruta, self.cifrado, datos))
        if ruta == "/api/alerta":
            token = env.get("HTTP_AUTHORIZATION", "")
            correcto = secrets.compare_digest(
                token.encode(), ("Bearer " + self.clave_admin).encode()
            )
            if not correcto:
                return _json({"error": "Clave incorrecta."}, HTTPStatus.FORBIDDEN)
            activar_alerta(self.ruta, datos.get("kit", ""), datos.get("activa"))
            return _json({"ok": True})
        return _json({"error": "Ruta desconocida."}, HTTPStatus.NOT_FOUND)

    def __call__(self, env: WSGIEnvironment, start: StartResponse) -> list[bytes]:
        """Devuelve una respuesta HTTP con un mensaje comprensible ante errores."""
        ruta = env["PATH_INFO"]
        try:
            if env.get("HTTP_HOST", "").split(":")[0] not in {"localhost", "127.0.0.1"}:
                resultado = _json(
                    {"error": "Host no autorizado."}, HTTPStatus.FORBIDDEN
                )
            elif env["REQUEST_METHOD"] == "GET":
                resultado = self._get(ruta, env)
            elif env["REQUEST_METHOD"] == "POST":
                resultado = self._post(ruta, env)
            else:
                resultado = _json(
                    {"error": "Método inválido."}, HTTPStatus.METHOD_NOT_ALLOWED
                )
        except ValueError as exc:
            resultado = _json({"error": str(exc)}, HTTPStatus.BAD_REQUEST)
        except LookupError:
            resultado = _json({"error": "Recurso desconocido."}, HTTPStatus.NOT_FOUND)
        except Exception:
            logging.getLogger("resceu").exception("Error interno de la aplicación")
            resultado = _json(
                {"error": "Error interno."}, HTTPStatus.INTERNAL_SERVER_ERROR
            )
        status, mime, body = resultado
        headers = [
            ("Content-Type", mime),
            ("Content-Length", str(len(body))),
            ("Cache-Control", "no-store"),
            ("X-Content-Type-Options", "nosniff"),
        ]
        if mime == "application/pdf":
            nombre = 'attachment; filename="ficha-resiliencia.pdf"'
            headers.append(("Content-Disposition", nombre))
        start(f"{status.value} {status.phrase}", headers)
        return [body]


def main() -> None:
    """Inicia el servidor y muestra la clave temporal del panel local."""
    clave = secrets.token_urlsafe(24)
    app = Aplicacion(APP.parent / "instance", clave)
    with make_server("127.0.0.1", PORT, app) as server:
        print(f"Web: http://127.0.0.1:{PORT} · Panel: /admin", flush=True)
        print(f"Clave temporal del panel: {clave}", flush=True)
        server.serve_forever()
