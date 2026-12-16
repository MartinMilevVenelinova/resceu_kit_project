# rescEU-Kit

Aplicación de la evaluación E2 de UF2406 para estimar provisiones de un hogar, comparar cuatro kits de emergencia y hacer una compra simulada. Cada pedido confirmado descuenta existencias en SQLite y dispone de un resumen y una factura PDF que se pueden volver a abrir.

**[Abrir la aplicación publicada en PythonAnywhere](https://martinmilevvene.pythonanywhere.com/)** · [Calculadora](https://martinmilevvene.pythonanywhere.com/#calculadora) · [Catálogo](https://martinmilevvene.pythonanywhere.com/#catalogo)

## Qué puedes probar

| Recorrido | Qué hace la aplicación |
| --- | --- |
| Planificar | La calculadora combina adultos, niños, mayores, mascotas, lactantes y días. El modo general usa 3 L y 2.000 kcal por persona y día. Dos adultos, un niño y un mayor durante tres días dan **36 L, 24.000 kcal y un botiquín**. El modo por edades conserva la variante del Día 4. Indica cuánto cubre el carrito y qué falta. |
| Comparar kits | Hay cuatro fichas con imágenes, unidades, formatos, precio y existencias. El kit familiar aporta **9 L** en seis botellas de 1,5 L y **6.000 kcal** entre lentejas, garbanzos, galletas y barritas. Los otros tres kits son el botiquín, el kit para apagones y la mochila de evacuación. |
| Navegar | El carrusel cambia cada 10 segundos mientras está activo. Admite pausa y navegación manual. Con movimiento reducido arranca en modo manual. La cabecera muestra las unidades del carrito y al añadir un kit aparece una confirmación. |
| [Crear cuenta](https://martinmilevvene.pythonanywhere.com/#/registro) | El catálogo, la calculadora y el carrito son públicos. Para introducir la dirección y pagar, crea una cuenta con un alias de prueba y una contraseña exclusiva de 12 a 128 caracteres o inicia sesión. La selección se mantiene al entrar. |
| Comprar | En el carrito puedes ajustar cantidades, introducir una dirección y un código postal ficticios y elegir tarjeta de prueba o Apple Pay simulado. Puedes ensayar una autorización o un rechazo. El carrito y el último hogar válido se conservan al recargar la misma pestaña. |
| Consultar el pedido | Tras confirmar se vacía el carrito y se abre una página propia con artículos, unidades, precios, descuento, IVA y total. En **Mi cuenta** puedes volver a abrir tus diez pedidos más recientes. Los pedidos nuevos y sus PDF requieren la sesión del comprador. Los anteriores al registro conservan su enlace privado. La descarga de la factura de prueba y la ficha de resiliencia comienza al confirmar y también está disponible desde el resumen. |
| Gestionar alertas y bonos | En `/admin`, el gestor puede consultar el inventario, reservar o liberar cualquiera de los cuatro kits, registrar envíos prioritarios simulados, bloquear o habilitar entregas en un código postal y emitir un bono tras revisar una acreditación ficticia de familia numerosa. |

### Cómo funciona el descuento

Al indicar tres o más niños aparece un aviso en la calculadora. Cualquier hogar puede consultar el descuento en el carrito. El tamaño del hogar no concede el descuento. El gestor revisa la acreditación ficticia en la práctica y emite el código desde `/admin` para un usuario registrado y su dirección de prueba. Si hay un bono vigente, aparece un aviso en **Mi cuenta** y en el carrito. Pulsa **Introducir bono**, escribe el código y pulsa **Comprobar bono**.

El bono de la práctica da un **15 % antes del IVA**, está vinculado a la cuenta y la dirección autorizadas, caduca a las 24 horas y se consume al confirmar una compra. El servidor comprueba su validez, la dirección y el stock dentro de la transacción. Si el pago se rechaza o falla la reserva, el bono sigue disponible mientras esté vigente.

| Dos kits familiares | Sin bono | Con bono válido |
| --- | ---: | ---: |
| Subtotal sin IVA | 240,00 € | 240,00 € |
| Descuento | 0,00 € | 36,00 € |
| IVA del ejercicio (21 %) | 50,40 € | 42,84 € |
| **Total de la factura** | **290,40 €** | **246,84 €** |

## Ejecutar en Windows

Con Python 3.11 o 3.12 y Git instalados, abre PowerShell y ejecuta estos comandos. La entrega está en `main` y la rama de trabajo es `develop`.

```powershell
git clone --branch main https://github.com/MartinMilevVenelinova/resceu_kit_project.git
cd resceu_kit_project
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe run.py
```

Abre [la web local](http://127.0.0.1:8000). La consola muestra la clave temporal del [panel local](http://127.0.0.1:8000/admin). El primer arranque carga el catálogo de muestra y los siguientes conservan las compras y el stock. Usa datos ficticios. Ctrl+C detiene el servidor.

## Cómo revisar la entrega

Prueba la calculadora con los valores iniciales y abre la ficha del kit familiar. Al comprar dos unidades, la confirmación y la primera página del PDF muestran el mismo total. La segunda página es el plan familiar imprimible. Para probar alertas y envíos, usa el panel local con su clave temporal. Los pasos y los resultados esperados figuran en el [manual](docs/manual.md).

## Datos y despliegue

| Componente | Dónde está |
| --- | --- |
| Servidor | `run.py` inicia el servidor local. PythonAnywhere carga `wsgi.application` desde `wsgi.py`. |
| Presentación | `app/templates/` contiene las páginas, `app/static/` contiene estilos, JavaScript e imágenes. `app/main.py` atiende HTTP. |
| Reglas y almacenamiento | `app/services/` aplica las reglas de cálculo, compra, bonos, alertas y generación del PDF. `app/models/` gestiona SQLite. |
| Persistencia | En local, `instance/` contiene la base y la clave de cifrado de las direcciones. En PythonAnywhere los datos se guardan en `~/.resceu-kit/`, fuera del directorio del código. Para restaurar pedidos y descifrar las direcciones hay que conservar juntos la base y su clave correspondiente. |
| Pruebas | `tests/` crea almacenes temporales e independientes. Los escenarios multiusuario abren conexiones HTTP en paralelo y comprueban también el estado final de SQLite. |

### Cuentas de demostración

Se utilizan alias ficticios, sin correo electrónico ni recuperación de contraseña. El servidor guarda la derivada PBKDF2-SHA256 con una sal aleatoria por cuenta y limita los intentos fallidos por alias. La sesión usa una cookie HttpOnly de ocho horas, con Secure en el dominio público. Al cerrar sesión se revoca la cookie y se vacían el formulario, el hogar y el carrito. Las compras y los PDF nuevos se verifican en el servidor. Al actualizar la base previa, los bonos antiguos sin titular requieren una nueva emisión.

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

El plan suma 34 puntos de historia y 4 puntos adicionales para tres tareas de preparación. El tablero conserva el alcance inicial. La [especificación final](docs/ers_fase2.md) vincula las ocho historias, sus escenarios Gherkin y los nueve requisitos del caso práctico 1.

- [Tablero Kanban del Día 1](docs/tablero.md)
- [Especificación de requisitos y matriz de trazabilidad](docs/ers_fase2.md)
- Diagramas UML de [casos de uso](docs/uml/01_casos_de_uso.md), [clases](docs/uml/02_clases_dominio.md) y [secuencia del checkout](docs/uml/03_secuencia_checkout.md)
- [Manual de usuario y mantenimiento](docs/manual.md)
- [Autoevaluación, pruebas y diferencias entre versiones de los materiales](docs/verificacion.md)
