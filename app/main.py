"""Servidor local de rescEU-Kit."""
import json
from pathlib import Path
from wsgiref.simple_server import make_server
from wsgiref.types import StartResponse, WSGIEnvironment

APP = Path(__file__).resolve().parent
PORT = 8000
ASSETS = {
    "/": ("templates/index.html", "text/html; charset=utf-8"),
    "/static/styles.css": ("static/styles.css", "text/css; charset=utf-8"),
    "/static/js/interfaz.js": ("static/js/interfaz.js", "text/javascript"),
    "/static/js/calculadora.js": ("static/js/calculadora.js", "text/javascript"),
    "/api/kits": ("static/kits.json", "application/json"),
}


def application(env: WSGIEnvironment, start: StartResponse) -> list[bytes]:
    """Sirve únicamente las rutas públicas de la aplicación."""
    asset = ASSETS.get(env["PATH_INFO"])
    if asset and env["REQUEST_METHOD"] == "GET":
        path, mime = asset
        body = (APP / path).read_bytes()
        status = "200 OK"
    else:
        body = json.dumps({"error": "Ruta desconocida."}).encode()
        mime, status = "application/json", "404 Not Found"
    start(status, [("Content-Type", mime), ("Content-Length", str(len(body)))])
    return [body]


def main() -> None:
    """Abre el servidor de prácticas en la interfaz local."""
    with make_server("127.0.0.1", PORT, application) as server:
        server.serve_forever()
