"""Verifica las respuestas HTTP y la auditoría con una base aislada."""

import json
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from uuid import uuid4

from app.main import Aplicacion
from app.models.database import conexion
from app.services.catalogo import catalogo


class PruebasHTTP(TestCase):
    def setUp(self) -> None:
        self.temporal = TemporaryDirectory()
        self.addCleanup(self.temporal.cleanup)
        self.app = Aplicacion(Path(self.temporal.name), "local")
        self.cookie = ""
        self.usuario = {"usuario": "prueba", "clave": "clave ficticia larga"}
        self.assertEqual(self.post("/api/registro", self.usuario)[0], 200)
        self.compra = {
            "lineas": {"medico": 1},
            "familia": False,
            "direccion": "Calle de Ejemplo 10",
            "solicitud": str(uuid4()),
        }

    def post(
        self, ruta: str, datos: dict, clave: str = "", **cabeceras: str
    ) -> tuple[int, dict]:
        body = json.dumps(datos).encode()
        env = {
            "PATH_INFO": ruta,
            "HTTP_HOST": "127.0.0.1",
            "HTTP_COOKIE": self.cookie,
            "HTTP_AUTHORIZATION": "Bearer " + clave,
            "REQUEST_METHOD": "POST",
            "CONTENT_TYPE": "application/json",
            "CONTENT_LENGTH": str(len(body)),
            "wsgi.input": BytesIO(body),
            **cabeceras,
        }
        estado = []

        def recibir(status, headers):
            estado.append(status)
            if "Set-Cookie" in dict(headers):
                self.cookie = dict(headers)["Set-Cookie"].split(";")[0]

        salida = self.app(env, recibir)
        return int(estado[0].split()[0]), json.loads(salida[0])

    def test_dominio_publico_y_origen_https(self) -> None:
        dominio = "resceu.example"
        self.app = Aplicacion(Path(self.temporal.name), "local", dominio)
        cabeceras = dict(HTTP_HOST=dominio, HTTP_ORIGIN="https://" + dominio)
        ruta = "/api/calcular"
        datos = {"adultos": 2, "ninos": 2, "mascotas": 1}
        self.assertEqual(self.post(ruta, datos, **cabeceras)[1]["agua"], 40.5)
        ejemplo = dict(adultos=2, ninos=1, mayores=1, dias=3)
        self.assertEqual(
            self.post(ruta, ejemplo, **cabeceras)[1],
            dict(agua=36, kcal=24000, botiquines=1),
        )
        self.assertEqual(self.post(ruta, datos)[0], 403)
        cabeceras["HTTP_ORIGIN"] = "https://otro.example"
        self.assertEqual(self.post(ruta, datos, **cabeceras)[0], 403)

    def test_alerta_zonal_en_checkout(self) -> None:
        alerta = {"codigo_postal": "28001", "activa": True}
        self.assertEqual(self.post("/api/alerta", alerta, "local")[0], 200)
        ruta = "/api/checkout"
        self.assertEqual(
            self.post(ruta, dict(self.compra, codigo_postal="28001"))[0], 423
        )
        self.assertEqual(self.post(ruta, self.compra)[0], 423)
        self.assertEqual(
            self.post(ruta, dict(self.compra, codigo_postal="28002"))[0], 200
        )

    def test_emision_protegida_y_consulta_bono(self) -> None:
        datos = {
            "usuario": "prueba",
            "direccion": self.compra["direccion"],
            "revisado": True,
        }
        ruta = "/api/bonos/emitir"
        self.assertEqual(self.post(ruta, datos)[0], 403)
        self.assertEqual(self.post(ruta, {**datos, "revisado": False}, "local")[0], 400)
        status, respuesta = self.post(ruta, datos, "local")
        self.assertEqual(status, 200)
        self.assertEqual(
            self.post("/api/bonos/comprobar", {**datos, **respuesta})[0], 200
        )

    def test_denegacion_de_pago(self) -> None:
        with self.assertLogs("resceu", "WARNING"):
            status, _ = self.post("/api/pedidos", {**self.compra, "pago": "rechazado"})
        self.assertEqual(status, 409)
        self.assertEqual(catalogo(self.app.ruta, "Médico/Trauma")[0]["stock"], 8)

    def test_confirmacion_muestra_el_pedido_guardado(self) -> None:
        _, recibo = self.post(
            "/api/pedidos", {**self.compra, "lineas": {"familiar": 2}}
        )
        env = {
            "PATH_INFO": "/pedido/" + recibo["pedido"],
            "HTTP_HOST": "127.0.0.1",
            "HTTP_COOKIE": self.cookie,
            "REQUEST_METHOD": "GET",
        }
        estados = []
        html = self.app(env, lambda estado, _: estados.append(estado))[0].decode()
        self.assertEqual(estados, ["200 OK"])
        for texto in (
            "Kit familiar 72h",
            "<td>2</td>",
            "240,00 €",
            "50,40 €",
            "290,40 €",
            recibo["ficha"],
        ):
            self.assertIn(texto, html)
        self.assertNotIn("El carrito está vacío", html)

    def test_panel_requiere_clave_y_devuelve_423(self) -> None:
        datos = {"kit": "medico", "activa": True}
        self.assertEqual(self.post("/api/alerta", datos)[0], 403)
        self.assertEqual(self.post("/api/alerta", datos, "local")[0], 200)
        with self.assertLogs("resceu", "WARNING"):
            self.assertEqual(self.post("/api/pedidos", self.compra)[0], 423)

    def test_compra_registra_info_sin_direccion(self) -> None:
        with self.assertLogs("resceu", "INFO") as registro:
            self.assertEqual(self.post("/api/pedidos", self.compra)[0], 200)
        self.assertNotIn(self.compra["direccion"], str(registro.output))

    def test_fallo_tecnico_registra_error_y_oculta_detalles(self) -> None:
        with conexion(self.app.ruta) as db:
            db.execute(
                "CREATE TRIGGER fallo BEFORE INSERT ON pedidos "
                "BEGIN SELECT RAISE(ABORT, 'diagnostico_sintetico'); END"
            )
        with self.assertLogs("resceu", "ERROR") as registro:
            status, respuesta = self.post("/api/pedidos", self.compra)
        self.assertEqual(status, 500)
        self.assertNotIn("diagnostico_sintetico", respuesta["error"])
        self.assertIn("diagnostico_sintetico", str(registro.output))
        self.assertNotIn(self.compra["direccion"], str(registro.output))

    def test_inventario_y_envio_prioritario(self) -> None:
        ruta = "/api/inventario"
        envio = dict(
            kit="familiar", cantidad=3, codigo_postal="28001", solicitud=str(uuid4())
        )
        for privada in (ruta, "/api/despachos"):
            self.assertEqual(self.post(privada, envio)[0], 403)
        self.assertEqual(self.post("/api/despachos", envio, "local")[0], 400)
        alerta = dict(kit="familiar", activa=True)
        self.assertEqual(self.post("/api/alerta", alerta, "local")[0], 200)
        self.assertEqual(catalogo(self.app.ruta)[0]["stock"], 0)
        civil = dict(self.compra, lineas={"familiar": 1})
        self.assertEqual(self.post("/api/checkout", civil)[0], 423)
        for _ in range(2):
            self.assertEqual(self.post("/api/despachos", envio, "local")[0], 200)
        distinto = dict(envio, cantidad=2)
        self.assertEqual(self.post("/api/despachos", distinto, "local")[0], 400)
        resumen = self.post(ruta, {}, "local")[1]
        self.assertEqual(len(resumen["despachos"]), 1)
        self.assertEqual(resumen["kits"][0]["stock"], 7)
        self.assertEqual(
            self.post("/api/alerta", dict(alerta, activa=False), "local")[0], 200
        )
        self.assertEqual(catalogo(self.app.ruta)[0]["stock"], 7)

    def test_despacho_rechaza_exceso_y_datos_invalidos(self) -> None:
        self.post("/api/alerta", dict(kit="medico", activa=True), "local")
        datos = dict(
            kit="medico", cantidad=9, codigo_postal="28001", solicitud=str(uuid4())
        )
        self.assertEqual(self.post("/api/despachos", datos, "local")[0], 409)
        for cambio in (
            dict(cantidad=False),
            dict(cantidad=-1),
            dict(codigo_postal="X"),
            dict(solicitud="X"),
        ):
            self.assertEqual(
                self.post("/api/despachos", {**datos, **cambio}, "local")[0], 400
            )
        resumen = self.post("/api/inventario", {}, "local")[1]
        self.assertEqual(resumen["despachos"], [])
        self.assertEqual(resumen["kits"][1]["stock"], 8)

    def get(self, ruta):
        env = dict(
            PATH_INFO=ruta,
            HTTP_HOST="127.0.0.1",
            REQUEST_METHOD="GET",
            HTTP_COOKIE=self.cookie,
        )
        estados = []
        salida = self.app(env, lambda status, _: estados.append(int(status.split()[0])))
        return estados[0], salida[0]

    def test_invitado_puede_planificar_pero_no_comprar(self):
        self.cookie = ""
        for ruta in ("/", "/api/kits", "/static/js/cuenta.js"):
            self.assertEqual(self.get(ruta)[0], 200)
        for ruta in ("/api/pedidos", "/api/checkout", "/api/bonos/comprobar"):
            self.assertEqual(self.post(ruta, self.compra)[0], 401)
        self.assertEqual(self.post("/api/calcular", {"adultos": 2})[0], 200)
        self.assertEqual(json.loads(self.get("/api/sesion")[1]), {"usuario": None})

    def test_registro_normaliza_y_protege_credenciales(self):
        for datos in (
            dict(usuario="a"),
            dict(usuario="in valido"),
            dict(clave="corta"),
            dict(usuario="PRUEBA"),
            dict(clave=" " * 14),
        ):
            self.assertEqual(
                self.post("/api/registro", {**self.usuario, **datos})[0], 400
            )
        with conexion(self.app.ruta) as db:
            fila = db.execute("SELECT * FROM usuarios").fetchone()
            self.assertNotIn(self.usuario["clave"], str(tuple(fila)))
            self.assertEqual(len(fila["derivada"]), 32)
            self.assertNotEqual(
                db.execute("SELECT huella FROM sesiones").fetchone()[0],
                self.cookie.split("=")[1],
            )

    def test_sesion_revocada_y_caducada(self):
        previa = self.cookie
        self.assertEqual(self.post("/api/salir", {})[0], 200)
        self.cookie = previa
        self.assertEqual(self.post("/api/pedidos", self.compra)[0], 401)
        datos = dict(self.usuario, usuario="PRUEBA")
        self.assertEqual(self.post("/api/login", datos)[1]["usuario"], "prueba")
        self.assertNotEqual(previa, self.cookie)
        with conexion(self.app.ruta) as db:
            db.execute("UPDATE sesiones SET vence=0")
        self.assertEqual(self.post("/api/checkout", self.compra)[0], 401)

    def test_intentos_limitados_y_recuperacion(self):
        self.post("/api/salir", {})
        datos = dict(self.usuario, clave="clave equivocada")
        for _ in range(6):
            self.assertEqual(self.post("/api/login", datos)[0], 401)
        self.assertEqual(self.post("/api/login", datos)[0], 429)
        with conexion(self.app.ruta) as db:
            db.execute("UPDATE intentos SET vence=0")
        self.assertEqual(self.post("/api/login", self.usuario)[0], 200)

    def test_pedido_y_pdf_exclusivos_y_reintento_ajeno(self):
        _, recibo = self.post("/api/pedidos", self.compra)
        rutas = ("/pedido/" + recibo["pedido"], recibo["ficha"])
        for ruta in rutas:
            self.assertEqual(self.get(ruta)[0], 200)
        self.post("/api/salir", {})
        for ruta in rutas:
            self.assertEqual(self.get(ruta)[0], 404)
        self.post("/api/registro", dict(self.usuario, usuario="otra"))
        for ruta in rutas:
            self.assertEqual(self.get(ruta)[0], 404)
        self.assertEqual(self.post("/api/pedidos", self.compra)[0], 400)
        self.assertEqual(
            self.post("/api/pedidos", dict(self.compra, usuario="prueba"))[0], 401
        )
        self.assertEqual(json.loads(self.get("/api/sesion")[1])["pedidos"], [])
        perfil = self.post("/api/login", self.usuario)[1]
        self.assertEqual(perfil["pedidos"][0]["id"], recibo["pedido"])
        self.assertNotIn("direccion", perfil["pedidos"][0])

    def test_bono_no_se_presta_a_otra_cuenta_en_el_mismo_domicilio(self):
        datos = dict(
            usuario="prueba", direccion=self.compra["direccion"], revisado=True
        )
        ruta = "/api/bonos/emitir"
        self.assertEqual(
            self.post(ruta, dict(datos, usuario="desconocido"), "local")[0], 400
        )
        _, bono = self.post(ruta, datos, "local")
        self.assertTrue(json.loads(self.get("/api/sesion")[1])["bono"])
        self.post("/api/registro", dict(self.usuario, usuario="otra"))
        compra = dict(self.compra, **bono, familia=True)
        for ruta in ("/api/bonos/comprobar", "/api/checkout"):
            self.assertEqual(self.post(ruta, compra)[0], 400)
        self.post("/api/login", self.usuario)
        self.assertEqual(self.post("/api/pedidos", compra)[1]["total"], 6685)
        self.assertFalse(json.loads(self.get("/api/sesion")[1])["bono"])

    def test_migracion_conserva_pedidos_antiguos(self):
        _, recibo = self.post("/api/pedidos", self.compra)
        with conexion(self.app.ruta) as db:
            for tabla in ("pedidos", "bonos_familia"):
                db.execute(f"DROP INDEX {tabla}_usuario")
                db.execute(f"ALTER TABLE {tabla} DROP COLUMN usuario")
        self.app = Aplicacion(Path(self.temporal.name), "local")
        self.cookie = ""
        self.assertEqual(self.get(recibo["ficha"])[0], 200)
        self.assertEqual(catalogo(self.app.ruta, "Médico/Trauma")[0]["stock"], 7)
