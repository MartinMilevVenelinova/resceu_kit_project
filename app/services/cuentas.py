"""Cuentas de prueba con alias y sesiones opacas revocables."""

import hashlib
import re
import secrets
import time
from http.cookies import CookieError, SimpleCookie
from pathlib import Path

from app.exceptions.errores_resceu import AccesoError, DemasiadosIntentosError
from app.models.database import conexion

DURACION = 8 * 3600
COOKIE = "resceu_sesion"


def alias(valor: object) -> str:
    """Normaliza un identificador ficticio de la tienda."""
    if not isinstance(valor, str) or not re.fullmatch(
        r"[a-zA-Z0-9_.-]{3,32}", valor.strip()
    ):
        raise ValueError("Usa de 3 a 32 letras sin tildes, números, puntos o guiones.")
    return valor.strip().lower()


def huella(cabecera: str) -> str:
    """Recupera solo el resumen del identificador recibido."""
    jar = SimpleCookie()
    try:
        jar.load(cabecera)
    except CookieError:
        return ""
    if COOKIE not in jar:
        return ""
    return hashlib.sha256(jar[COOKIE].value.encode()).hexdigest()


def cookie(token: str, publico: bool) -> str:
    """Genera una cookie limitada al host y a HTTPS en la web publicada."""
    edad = DURACION if token else 0
    return f"{COOKIE}={token}; Path=/; Max-Age={edad}; HttpOnly; SameSite=Lax" + (
        "; Secure" if publico else ""
    )


def _intento(ruta: Path, nombre: str, ahora: int):
    with conexion(ruta) as db:
        db.execute("DELETE FROM intentos WHERE vence<=?", (ahora,))
        fila = db.execute(
            "SELECT cantidad FROM intentos WHERE nombre=?", (nombre,)
        ).fetchone()
        if fila and fila[0] >= 6:
            raise DemasiadosIntentosError("Demasiados intentos. Espera 10 minutos.")
        db.execute(
            "INSERT INTO intentos VALUES(?,1,?) ON CONFLICT(nombre) "
            "DO UPDATE SET cantidad=cantidad+1",
            (nombre, ahora + 600),
        )
        return db.execute("SELECT * FROM usuarios WHERE nombre=?", (nombre,)).fetchone()


def acceder(ruta: Path, datos: dict, alta: bool, previa: str) -> tuple[str, str]:
    """Registra o autentica una cuenta y reemplaza la sesión del navegador."""
    nombre = alias(datos.get("usuario"))
    clave = datos.get("clave")
    if not isinstance(clave, str) or not 12 <= len(clave) <= 128 or not clave.strip():
        raise ValueError("La contraseña debe tener entre 12 y 128 caracteres.")
    ahora = int(time.time())
    fila = _intento(ruta, nombre, ahora)
    sal = secrets.token_bytes(16) if alta or not fila else fila["sal"]
    derivada = hashlib.pbkdf2_hmac("sha256", clave.encode(), sal, 600_000)
    if not alta and (
        not fila or not secrets.compare_digest(derivada, fila["derivada"])
    ):
        raise AccesoError("Usuario o contraseña incorrectos.")
    token = secrets.token_urlsafe(32)
    with conexion(ruta) as db:
        if alta:
            alta_db = db.execute(
                "INSERT OR IGNORE INTO usuarios VALUES(?,?,?)", (nombre, sal, derivada)
            )
            if not alta_db.rowcount:
                raise ValueError("Ese usuario ya existe. Inicia sesión o elige otro.")
        db.execute("DELETE FROM intentos WHERE nombre=?", (nombre,))
        db.execute("DELETE FROM sesiones WHERE vence<=? OR huella=?", (ahora, previa))
        db.execute(
            "INSERT INTO sesiones VALUES(?,?,?)",
            (hashlib.sha256(token.encode()).hexdigest(), nombre, ahora + DURACION),
        )
    return nombre, token


def salir(ruta: Path, identificador: str) -> None:
    """Revoca exclusivamente la sesión actual."""
    with conexion(ruta) as db:
        db.execute("DELETE FROM sesiones WHERE huella=?", (identificador,))


def identificar(ruta: Path, identificador: str) -> str | None:
    """Resuelve una sesión vigente desde la cookie."""
    if not identificador:
        return None
    with conexion(ruta) as db:
        fila = db.execute(
            "SELECT usuario FROM sesiones WHERE huella=? AND vence>?",
            (identificador, int(time.time())),
        ).fetchone()
        return fila[0] if fila else None


def perfil(ruta: Path, usuario: str | None) -> dict:
    """Muestra el aviso de bono y los últimos pedidos propios sin datos de entrega."""
    if not usuario:
        return {"usuario": None}
    with conexion(ruta) as db:
        bono = db.execute(
            "SELECT 1 FROM bonos_familia WHERE usuario=? AND vence>?",
            (usuario, int(time.time())),
        ).fetchone()
        pedidos = db.execute(
            "SELECT id,total FROM pedidos WHERE usuario=? ORDER BY rowid DESC LIMIT 10",
            (usuario,),
        )
        return {
            "usuario": usuario,
            "bono": bool(bono),
            "pedidos": [dict(p) for p in pedidos],
        }


def autorizar_recibo(ruta: Path, pedido: str, usuario: str | None) -> None:
    """Mantiene los enlaces históricos y protege los nuevos por propietario."""
    with conexion(ruta) as db:
        fila = db.execute(
            "SELECT usuario FROM pedidos WHERE id=?", (pedido,)
        ).fetchone()
        if not fila or (fila[0] and fila[0] != usuario):
            raise LookupError
