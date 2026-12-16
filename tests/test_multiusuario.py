"""Compras simultáneas mediante clientes HTTP y una base SQLite temporal."""

import json
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from http.client import HTTPConnection
from socketserver import ThreadingMixIn
from threading import Barrier, Thread
from uuid import uuid4
from wsgiref.simple_server import WSGIServer, make_server

import pytest

from app.main import AccesoLocal, Aplicacion
from app.models.database import conexion


class ServidorConcurrente(ThreadingMixIn, WSGIServer):
    """Admite solicitudes simultáneas en el puerto local asignado por el sistema."""

    request_queue_size = 32


@contextmanager
def servir(instancia):
    app = Aplicacion(instancia, "clave-de-prueba")
    with make_server("127.0.0.1", 0, app, ServidorConcurrente, AccesoLocal) as servidor:
        hilo = Thread(target=servidor.serve_forever)
        hilo.start()
        try:
            yield servidor.server_port
        finally:
            servidor.shutdown()
            hilo.join()


def registrar(puerto, usuario):
    estado, cookie = peticion(
        puerto, "/api/registro", dict(usuario=usuario, clave="clave de prueba")
    )
    assert estado == 200 and cookie
    return cookie


def peticion(puerto, ruta, datos=None, gestor=False, cookie=""):
    cliente = HTTPConnection("127.0.0.1", puerto, timeout=15)
    try:
        cabeceras = {"Content-Type": "application/json"}
        if cookie:
            cabeceras["Cookie"] = cookie
        if gestor:
            cabeceras["Authorization"] = "Bearer clave-de-prueba"
        cliente.request(
            "GET" if datos is None else "POST",
            ruta,
            None if datos is None else json.dumps(datos),
            cabeceras,
        )
        respuesta = cliente.getresponse()
        cuerpo = respuesta.read()
        if ruta == "/api/registro" and respuesta.status == 200:
            return respuesta.status, respuesta.getheader("Set-Cookie").split(";")[0]
        if respuesta.getheader("Content-Type").startswith("application/json"):
            cuerpo = json.loads(cuerpo)
        return respuesta.status, cuerpo
    finally:
        cliente.close()


def compra(numero):
    return {
        "solicitud": str(uuid4()),
        "lineas": {"medico": 1},
        "direccion": f"Calle de Prueba {numero}",
        "codigo_postal": "28001",
    }


@pytest.mark.parametrize(
    "caso,esperados",
    [
        ("ocho unidades", {200: 8, 409: 4}),
        ("misma solicitud", {200: 12}),
        ("mismo bono", {200: 1, 400: 11}),
    ],
)
def test_doce_compras_concurrentes(tmp_path, caso, esperados):
    solicitudes = [compra(i) for i in range(12)]
    with servir(tmp_path) as puerto:
        cookies = [registrar(puerto, "hogar0")] * 12
        if caso == "ocho unidades":
            for i in range(1, 12):
                cookies[i] = registrar(puerto, "hogar" + str(i))
        if caso == "misma solicitud":
            solicitudes = [solicitudes[0]] * len(solicitudes)
        if caso == "mismo bono":
            direccion = solicitudes[0]["direccion"]
            estado, bono = peticion(
                puerto,
                "/api/bonos/emitir",
                {"usuario": "hogar0", "direccion": direccion, "revisado": True},
                gestor=True,
            )
            assert estado == 200
            for datos in solicitudes:
                datos.update(direccion=direccion, familia=True, bono=bono["bono"])

        inicio = Barrier(len(solicitudes))

        def enviar(datos, cookie):
            inicio.wait(timeout=10)
            return peticion(puerto, "/api/checkout", datos, cookie=cookie)

        with ThreadPoolExecutor(max_workers=len(solicitudes)) as pool:
            respuestas = list(pool.map(enviar, solicitudes, cookies))
        codigos = [codigo for codigo, _ in respuestas]
        assert {c: codigos.count(c) for c in set(codigos)} == esperados
        total = 6685 if caso == "mismo bono" else 7865
        assert all(r["total"] == total for c, r in respuestas if c == 200)
        confirmados = {r["pedido"] for c, r in respuestas if c == 200}
        pedidos = 8 if caso == "ocho unidades" else 1
        assert len(confirmados) == pedidos
        with conexion(tmp_path / "resceu.db") as db:
            assert db.execute("SELECT COUNT(*) FROM pedidos").fetchone()[0] == pedidos
            assert (
                db.execute("SELECT SUM(cantidad) FROM lineas").fetchone()[0] == pedidos
            )
            stock = db.execute("SELECT stock FROM kits WHERE id='medico'").fetchone()
            assert stock[0] == 8 - pedidos
            assert db.execute("SELECT COUNT(*) FROM bonos_familia").fetchone()[0] == 0


def test_reinicio_conserva_pedidos_independientes(tmp_path):
    recibos = []
    with servir(tmp_path) as puerto:
        for i, kit in enumerate(("familiar", "mochila")):
            datos = dict(compra(i), lineas={kit: 1})
            cookie = registrar(puerto, "cliente" + str(i))
            estado, recibo = peticion(puerto, "/api/checkout", datos, cookie=cookie)
            assert estado == 200
            recibos.append((recibo, cookie))
    assert recibos[0][0]["pedido"] != recibos[1][0]["pedido"]
    with servir(tmp_path) as puerto:
        for (recibo, cookie), total in zip(recibos, ("145,20 €", "59,29 €")):
            estado, pagina = peticion(
                puerto, "/pedido/" + recibo["pedido"], cookie=cookie
            )
            assert estado == 200 and total in pagina.decode()
            assert pagina.count(recibo["pedido"].encode()) >= 1
            otro = next(r for r, _ in recibos if r != recibo)
            assert otro["pedido"].encode() not in pagina
            estado, pdf = peticion(puerto, recibo["ficha"], cookie=cookie)
            assert estado == 200 and pdf.startswith(b"%PDF-")
        estado, kits = peticion(puerto, "/api/kits")
        assert estado == 200
        assert {k["id"]: k["stock"] for k in kits} == {
            "familiar": 9,
            "medico": 8,
            "blackout": 6,
            "mochila": 11,
        }


def test_alerta_zonal_durante_dos_carritos_abiertos(tmp_path):
    afectados = compra(1)
    vecinos = dict(compra(2), codigo_postal="28002")
    with servir(tmp_path) as puerto:
        uno = registrar(puerto, "primero")
        dos = registrar(puerto, "segundo")
        # Ambos hogares consultan el inventario antes de la intervención del gestor.
        for _ in (afectados, vecinos):
            estado, kits = peticion(puerto, "/api/kits")
            assert estado == 200 and len(kits) == 4
        zona = {"codigo_postal": afectados["codigo_postal"]}
        activar = dict(zona, activa=True)
        ruta = "/api/alerta"
        assert peticion(puerto, ruta, activar, gestor=True)[0] == 200
        assert peticion(puerto, "/api/checkout", afectados, cookie=uno)[0] == 423
        assert peticion(puerto, "/api/checkout", vecinos, cookie=dos)[0] == 200
        assert peticion(puerto, ruta, dict(zona, activa=False), gestor=True)[0] == 200
        assert peticion(puerto, "/api/checkout", afectados, cookie=uno)[0] == 200
        with conexion(tmp_path / "resceu.db") as db:
            assert db.execute("SELECT COUNT(*) FROM pedidos").fetchone()[0] == 2
            assert (
                db.execute("SELECT stock FROM kits WHERE id='medico'").fetchone()[0]
                == 6
            )


def test_despachos_sobre_la_misma_reserva(tmp_path):
    with servir(tmp_path) as puerto:
        datos = dict(kit="blackout", activa=True)
        assert peticion(puerto, "/api/alerta", datos, gestor=True)[0] == 200
        inicio = Barrier(2)

        def enviar(zona):
            envio = dict(
                kit="blackout", cantidad=5, solicitud=str(uuid4()), codigo_postal=zona
            )
            inicio.wait(timeout=10)
            return peticion(puerto, "/api/despachos", envio, gestor=True)[0]

        with ThreadPoolExecutor(max_workers=2) as pool:
            assert sorted(pool.map(enviar, ["28001", "28002"])) == [200, 409]
        estado, resumen = peticion(puerto, "/api/inventario", {}, gestor=True)
        assert estado == 200 and len(resumen["despachos"]) == 1
        assert resumen["kits"][2]["stock"] == 1
