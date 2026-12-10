"""Entrada WSGI para publicar la práctica en el dominio de PadelUrban."""

import secrets
from pathlib import Path

from app.main import Aplicacion
from app.utils.auditoria import configurar_logger

DATOS = Path.home() / ".resceu-kit"
DOMINIO = "martinmilevvene.pythonanywhere.com"
DATOS.mkdir(mode=0o700, exist_ok=True)
configurar_logger(DATOS / "logs")
archivo_clave = DATOS / "admin.key"
clave = (
    archivo_clave.read_text(encoding="utf-8").strip() if archivo_clave.exists() else ""
)
application = Aplicacion(DATOS, clave or secrets.token_urlsafe(32), DOMINIO)
