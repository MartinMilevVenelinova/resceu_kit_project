"""Pruebas de dominio e integración compatibles con Pytest y unittest."""

import sqlite3
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Barrier
from unittest import TestCase
from uuid import uuid4

from app.main import Aplicacion
from app.models.database import conexion
from app.services.bonos import emitir
from app.services.calculadora import calcular
from app.services.catalogo import activar_alerta, catalogo
from app.services.ficha import generar_ficha
from app.services.pedidos import importes, procesar_compra


class PruebasResceu(TestCase):
    """Cada prueba usa su propia base temporal y una dirección ficticia."""

    def setUp(self) -> None:
        self.temporal = TemporaryDirectory()
        self.addCleanup(self.temporal.cleanup)
        self.app = Aplicacion(Path(self.temporal.name), "clave-de-prueba")
        self.ruta = self.app.ruta
        with conexion(self.ruta) as db:
            db.execute("INSERT INTO usuarios VALUES('hogar', X'00', X'00')")

    def comprar(self, **cambios: object) -> dict:
        datos = dict(
            solicitud=str(uuid4()),
            direccion="Calle de Ejemplo 10",
            familia=False,
            lineas={"familiar": 2},
        )
        return procesar_compra(
            self.ruta, self.app.cifrado, {**datos, **cambios}, "hogar"
        )

    def test_hogar_cuatro_personas(self) -> None:
        self.assertEqual(
            calcular(dict(adultos=2, ninos=1, mayores=1, dias=3)),
            dict(agua=36, kcal=24000, botiquines=1),
        )

    def test_perfiles_opcionales_y_compatibilidad(self) -> None:
        hogar = dict(adultos=2, ninos=1, mayores=1)
        self.assertEqual(calcular(dict(hogar, perfiles=True))["kcal"], 22200)
        extras = dict(hogar, mascotas=1, lactantes=1, perfiles=False)
        self.assertEqual(calcular(extras), dict(agua=43.5, kcal=24000, botiquines=1))
        with self.assertRaises(ValueError):
            calcular(dict(hogar, perfiles="no"))

    def test_ejemplo_entregable_y_lactante(self) -> None:
        hogar = dict(adultos=2, ninos=2, mascotas=1, dias=3)
        self.assertEqual(calcular(hogar), dict(agua=40.5, kcal=21600, botiquines=1))
        self.assertEqual(calcular({**hogar, "lactantes": 1})["agua"], 43.5)
        with self.assertRaises(ValueError):
            calcular({**hogar, "lactantes": 3})

    def test_calculadora_limites(self) -> None:
        for datos in ({}, {"adultos": -1}, {"adultos": 1, "dias": 0}):
            with self.subTest(datos=datos), self.assertRaises(ValueError):
                calcular(datos)

    def test_catalogo_segmentado(self) -> None:
        kits = catalogo(self.ruta)
        self.assertEqual(len({k["categoria"] for k in kits}), 4)
        self.assertEqual(catalogo(self.ruta, "Médico/Trauma")[0]["id"], "medico")

    def test_precio_y_descuento(self) -> None:
        self.assertEqual(importes(20000, True), (3000, 3570, 20570))
        self.assertEqual(importes(20000, False), (0, 4200, 24200))
        codigo = emitir(self.ruta, self.app.cifrado, "Calle de Ejemplo 10", "hogar")
        solicitud = str(uuid4())
        recibo = self.comprar(familia=True, bono=codigo, solicitud=solicitud)
        self.assertEqual(recibo["total"], 24684)
        self.assertEqual(
            self.comprar(familia=True, bono=codigo, solicitud=solicitud), recibo
        )
        with self.assertRaises(ValueError):
            self.comprar(familia=True, bono=codigo)

    def test_descuento_exige_bono_vigente_del_hogar(self) -> None:
        codigo = emitir(self.ruta, self.app.cifrado, "Calle de Ejemplo 10", "hogar")
        for cambios in (
            {},
            {"bono": "incorrecto"},
            {"bono": codigo, "direccion": "Otro hogar 2"},
        ):
            with self.subTest(cambios=cambios), self.assertRaises(ValueError):
                self.comprar(familia=True, **cambios)
        with conexion(self.ruta) as db:
            db.execute("UPDATE bonos_familia SET vence=0")
        with self.assertRaises(ValueError):
            self.comprar(familia=True, bono=codigo)
        self.assertEqual(catalogo(self.ruta)[0]["stock"], 10)

    def test_bono_se_conserva_si_falla_stock(self) -> None:
        codigo = emitir(self.ruta, self.app.cifrado, "Calle de Ejemplo 10", "hogar")
        with self.assertRaises(ValueError):
            self.comprar(familia=True, bono=codigo, lineas={"medico": 99})
        self.assertEqual(self.comprar(familia=True, bono=codigo)["total"], 24684)

    def test_cantidad_invalida(self) -> None:
        for n in (False, 0, -1, 1.5):
            with self.subTest(n=n), self.assertRaises(ValueError):
                self.comprar(lineas={"medico": n})

    def test_direccion_invalida(self) -> None:
        with self.assertRaises(ValueError):
            self.comprar(direccion="   ")

    def test_sin_stock_revierte_todo_el_carrito(self) -> None:
        with self.assertRaisesRegex(ValueError, "Stock insuficiente"):
            self.comprar(lineas={"familiar": 1, "medico": 99})
        self.assertEqual(catalogo(self.ruta)[0]["stock"], 10)
        with conexion(self.ruta) as db:
            self.assertEqual(
                db.execute("SELECT COUNT(*) FROM pedidos").fetchone()[0], 0
            )

    def test_fallo_de_escritura_revierte_pedido_y_stock(self) -> None:
        with conexion(self.ruta) as db:
            db.execute(
                "CREATE TRIGGER fallo BEFORE INSERT ON lineas "
                "BEGIN SELECT RAISE(ABORT, 'fallo de prueba'); END"
            )
        with self.assertRaises(sqlite3.IntegrityError):
            self.comprar()
        self.assertEqual(catalogo(self.ruta)[0]["stock"], 10)
        with conexion(self.ruta) as db:
            self.assertEqual(
                db.execute("SELECT COUNT(*) FROM pedidos").fetchone()[0], 0
            )

    def test_reintento_no_duplica(self) -> None:
        solicitud = str(uuid4())
        recibo = self.comprar(solicitud=solicitud)
        self.assertEqual(self.comprar(solicitud=solicitud), recibo)
        with self.assertRaises(ValueError):
            self.comprar(solicitud=solicitud, lineas={"medico": 2})
        self.assertEqual(catalogo(self.ruta)[0]["stock"], 8)

    def test_direccion_cifrada(self) -> None:
        self.comprar()
        with conexion(self.ruta) as db:
            token = db.execute("SELECT direccion FROM pedidos").fetchone()[0]
        self.assertNotIn(b"Calle", token)
        self.assertEqual(self.app.cifrado.decrypt(token), b"Calle de Ejemplo 10")

    def test_alerta_seleccionada_y_liberacion(self) -> None:
        activar_alerta(self.ruta, "medico", True)
        with self.assertRaisesRegex(ValueError, "Alerta Roja"):
            self.comprar(lineas={"medico": 1})
        self.comprar()
        activar_alerta(self.ruta, "medico", False)
        self.assertEqual(catalogo(self.ruta, "Médico/Trauma")[0]["stock"], 8)

    def test_ultima_unidad_concurrente(self) -> None:
        inicio = Barrier(2)

        def intentar() -> bool:
            inicio.wait(timeout=5)
            try:
                self.comprar(lineas={"familiar": 10})
            except ValueError:
                return False
            return True

        with ThreadPoolExecutor(max_workers=2) as pool:
            futuros = [pool.submit(intentar) for _ in range(2)]
            self.assertEqual(sum(f.result() for f in futuros), 1)
        self.assertEqual(catalogo(self.ruta)[0]["stock"], 0)

    def test_ficha_pdf(self) -> None:
        pedido = self.comprar()["pedido"]
        pdf = generar_ficha(self.ruta, pedido)
        self.assertTrue(pdf.startswith(b"%PDF-"))
        self.assertTrue(pdf.rstrip().endswith(b"%%EOF"))

    def test_ficha_inexistente(self) -> None:
        with self.assertRaises(LookupError):
            generar_ficha(self.ruta, "desconocido")
