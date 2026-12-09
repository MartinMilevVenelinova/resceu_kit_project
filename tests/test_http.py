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
        self.compra = {
            "lineas": {"medico": 1},
            "familia": False,
            "direccion": "Calle de Ejemplo 10",
            "solicitud": str(uuid4()),
        }

    def post(self, ruta: str, datos: dict, clave: str = "") -> tuple[int, dict]:
        body = json.dumps(datos).encode()
        env = {
            "PATH_INFO": ruta,
            "HTTP_HOST": "127.0.0.1",
            "HTTP_AUTHORIZATION": "Bearer " + clave,
            "REQUEST_METHOD": "POST",
            "CONTENT_TYPE": "application/json",
            "CONTENT_LENGTH": str(len(body)),
            "wsgi.input": BytesIO(body),
        }
        estado = []
        salida = self.app(env, lambda status, headers: estado.append(status))
        return int(estado[0].split()[0]), json.loads(salida[0])

    def test_denegacion_de_pago(self) -> None:
        with self.assertLogs("resceu", "WARNING"):
            status, _ = self.post("/api/pedidos", {**self.compra, "pago": "rechazado"})
        self.assertEqual(status, 409)
        self.assertEqual(catalogo(self.app.ruta, "Médico/Trauma")[0]["stock"], 8)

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
