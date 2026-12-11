# rescEU-Kit

Aplicación de la evaluación E2 de UF2406 para calcular provisiones, comparar cuatro kits de emergencia y simular una compra con factura PDF.

**[Abrir la aplicación publicada](https://martinmilevvene.pythonanywhere.com/)** · **[Leer el README de la entrega completa](https://github.com/MartinMilevVenelinova/resceu_kit_project/blob/develop/README.md)**

El código de la web y las instrucciones de instalación están en la [rama develop](https://github.com/MartinMilevVenelinova/resceu_kit_project/tree/develop). Allí puedes consultar también el [manual de usuario](https://github.com/MartinMilevVenelinova/resceu_kit_project/blob/develop/docs/manual.md) y los [resultados de las pruebas](https://github.com/MartinMilevVenelinova/resceu_kit_project/blob/develop/docs/verificacion.md).

## Planificación original del Día 1

Planificación de una plataforma para consultar y adquirir kits de emergencia de 72 horas. La entrega de UD1 reúne el plan de trabajo, el repositorio local y el [tablero Kanban](docs/tablero.md).

Aplicación de la evaluación E2 de UF2406 para estimar provisiones de un hogar, comparar cuatro kits de emergencia y hacer una compra simulada. Cada pedido confirmado descuenta existencias en SQLite y dispone de un resumen y una factura PDF que se pueden volver a abrir.

**[Abrir la aplicación publicada en PythonAnywhere](https://martinmilevvene.pythonanywhere.com/)** · [Calculadora](https://martinmilevvene.pythonanywhere.com/#calculadora) · [Catálogo](https://martinmilevvene.pythonanywhere.com/#catalogo)

## Qué puedes probar

| Recorrido | Qué hace la aplicación |
| --- | --- |
| Planificar | La calculadora combina adultos, niños, mayores, mascotas, lactantes y días. Con las reglas del ejercicio, dos adultos, dos niños y una mascota durante tres días dan **40,5 L, 21.600 kcal y un botiquín**. Indica cuánto cubre el carrito y qué falta. |
| Comparar kits | Hay cuatro fichas con imágenes, unidades, formatos, precio y existencias. El kit familiar aporta **9 L** en seis botellas de 1,5 L y **6.000 kcal** entre lentejas, garbanzos, galletas y barritas. Los otros tres kits son el botiquín, el kit para apagones y la mochila de evacuación. |
| Navegar | El carrusel cambia cada 10 segundos mientras está activo. Admite pausa y navegación manual. Con movimiento reducido arranca en modo manual. La cabecera muestra las unidades del carrito y al añadir un kit aparece una confirmación. |
| Comprar | En el carrito puedes ajustar cantidades, introducir una dirección y un código postal ficticios y elegir tarjeta de prueba o Apple Pay simulado. Puedes ensayar una autorización o un rechazo. El carrito y el último hogar válido se conservan al recargar la misma pestaña. |
| Consultar el pedido | Tras confirmar se vacía el carrito y se abre una página propia con artículos, unidades, precios, descuento, IVA y total. Guarda ese enlace para volver al pedido. La descarga de la factura de prueba y la ficha de resiliencia comienza al confirmar y también está disponible desde el resumen. |
| Gestionar alertas y bonos | En `/admin`, el gestor puede reservar o liberar el kit médico, bloquear o habilitar entregas en un código postal y emitir un bono tras revisar una acreditación ficticia de familia numerosa. |

### Cómo funciona el descuento

El bono de la práctica da un **15 % antes del IVA**, está vinculado a la dirección autorizada, caduca a las 24 horas y se consume al confirmar una compra. El servidor comprueba su validez, la dirección y el stock dentro de la transacción. Si el pago se rechaza o falla la reserva, el bono sigue disponible mientras esté vigente.

| Dos kits familiares | Sin bono | Con bono válido |
| --- | ---: | ---: |
| Subtotal sin IVA | 240,00 € | 240,00 € |
| Descuento | 0,00 € | 36,00 € |
| IVA del ejercicio (21 %) | 50,40 € | 42,84 € |
| **Total de la factura** | **290,40 €** | **246,84 €** |

## Ejecutar en Windows

Con Python 3.11 o 3.12 y Git instalados, abre PowerShell y ejecuta estos comandos. La aplicación publicada y el desarrollo de la entrega corresponden a la rama `develop`.

```powershell
git clone --branch develop https://github.com/MartinMilevVenelinova/resceu_kit_project.git
cd resceu_kit_project
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe run.py
```

Abre [la web local](http://127.0.0.1:8000). La consola muestra la clave temporal del [panel local](http://127.0.0.1:8000/admin). El primer arranque carga el catálogo de muestra y los siguientes conservan las compras y el stock. Usa datos ficticios. Ctrl+C detiene el servidor.

## Datos y despliegue

| Componente | Dónde está |
| --- | --- |
| Servidor | `run.py` inicia el servidor local. PythonAnywhere carga `wsgi.application` desde `wsgi.py`. |
| Presentación | `app/templates/` contiene las páginas, `app/static/` contiene estilos, JavaScript e imágenes. `app/main.py` atiende HTTP. |
| Reglas y almacenamiento | `app/services/` aplica las reglas de cálculo, compra, bonos, alertas y generación del PDF. `app/models/` gestiona SQLite. |
| Persistencia | En local, `instance/` contiene la base y la clave de cifrado de las direcciones. En PythonAnywhere los datos se guardan en `~/.resceu-kit/`, fuera del directorio del código. Para restaurar pedidos y descifrar las direcciones hay que conservar juntos la base y su clave correspondiente. |
| Pruebas | `tests/` crea almacenes temporales e independientes. Los escenarios multiusuario abren conexiones HTTP en paralelo y comprueban también el estado final de SQLite. |

## Verificación

Desde la raíz del proyecto y con el entorno instalado:

```powershell
.\.venv\Scripts\python.exe -m pytest -q --cov=app --cov-report=term-missing
.\.venv\Scripts\python.exe -m black --check app tests run.py wsgi.py
.\.venv\Scripts\python.exe -m flake8 app tests run.py wsgi.py --max-line-length=88 --max-complexity=10 --statistics
.\.venv\Scripts\python.exe -m pip check
```

Para repetir únicamente las simulaciones concurrentes y la prueba de persistencia, ejecuta `.\.venv\Scripts\python.exe -m pytest -v tests/test_multiusuario.py`. Los resultados por escenario y el alcance de las comprobaciones en la web publicada están en [la verificación de la entrega](docs/verificacion.md).

## Planificación y entregables del curso

**Autor de la práctica** — Martín. Se eligió Scrum para revisar el catálogo y la calculadora antes de cerrar las reglas de compra y alertas. En esta práctica individual Martín asumió los papeles de Product Owner (prioridades y aceptación), Scrum Master (tablero y bloqueos) y desarrollador (implementación y pruebas).

| Sprint previsto en el Día 1 | Objetivo | Historias | Puntos |
| --- | --- | --- | ---: |
| 1 | Calculadora, catálogo y navegación accesible | HU-01 a HU-03 | 10 |
| 2 | Carrito, compra transaccional y PDF | HU-04 a HU-06 | 16 |
| 3 | Protección Civil, privacidad y registro de incidencias | HU-07 y HU-08 | 8 |

El plan suma 34 puntos de historia y 4 puntos adicionales para tres tareas de preparación. El tablero conserva el alcance inicial. El cálculo implementado sigue las cantidades por perfil del Entregable del Día 4.

- [Tablero Kanban del Día 1](docs/tablero.md)
- [Especificación de requisitos y matriz de trazabilidad](docs/ers_fase2.md)
- Diagramas UML de [casos de uso](docs/uml/01_casos_de_uso.md), [clases](docs/uml/02_clases_dominio.md) y [secuencia del checkout](docs/uml/03_secuencia_checkout.md)
- [Manual de usuario y mantenimiento](docs/manual.md)
- [Autoevaluación, pruebas y diferencias entre versiones de los materiales](docs/verificacion.md)
