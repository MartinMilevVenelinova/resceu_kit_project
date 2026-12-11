# rescEU-Kit · Especificación de requisitos del software

La versión de entrega aplica el cálculo por perfiles del Entregable del Día 4. El ejemplo de dos adultos, dos niños y una mascota durante tres días da 40,5 L y 21.600 kcal. El criterio de publicación y las verificaciones están en [la revisión final](verificacion.md). El contenido de la ERS preliminar que sigue conserva el escenario inicial de planificación.


**FASE 2 · Borrador para revisión.** La guía del Día 2 fija los requisitos y el cálculo de referencia. Se conservan los tres sprints del [plan Scrum](../README.md) y los identificadores de las ocho historias del [tablero](tablero.md).

## 1. Requisitos funcionales

| ID | Comportamiento requerido | Comprobación prevista | Historia |
| --- | --- | --- | --- |
| RF-01 · Calculadora de 72 horas | El ciudadano podrá introducir la composición de su hogar y los días de autonomía. Para el ejercicio, el sistema calculará 3 litros de agua y 2.000 kcal por persona y día y recomendará un kit familiar. | Con 4 personas y 3 días, la pantalla deberá mostrar 36 L y 24.000 kcal, junto con el precio del kit recomendado y la opción de añadirlo al carrito. | HU-01 |
| RF-02 · Catálogo | El ciudadano podrá consultar los kits agrupados en cuatro categorías. | El catálogo deberá mostrar Kit 72h Familiar, Kit Médico/Trauma, Kit Blackout Energético y Mochila de Evacuación Rápida (Go Bag). Al elegir una categoría se podrán consultar sus kits. | HU-02 |
| RF-03 · Carrito y checkout | El comprador podrá añadir kits, modificar cantidades y confirmar un pedido simulado. El sistema comprobará las existencias al cambiar la cantidad y antes de confirmar el pedido. | Con 1 unidad disponible, un intento de comprar 2 deberá indicar stock insuficiente. Si hay existencias para la cantidad solicitada, la confirmación deberá descontar esa cantidad una sola vez. | HU-04, HU-05 |
| RF-04 · Bloqueo por Alerta Roja | Protección Civil podrá bloquear la venta individual de los kits médicos seleccionados y reservar sus existencias para envíos prioritarios. | Con la Alerta Roja aplicada a un kit médico que tiene stock, un comprador no podrá confirmar su compra. Las unidades bloqueadas seguirán reservadas para Protección Civil. | HU-07 |
| RF-05 · Ficha de emergencia | Al completar un pedido, el sistema facilitará al comprador la descarga automática de una Ficha de Resiliencia en PDF con consejos de supervivencia familiar para 72 horas. | Tras confirmar un pedido, el comprador deberá recibir un PDF que pueda abrir y consultar sin conexión. | HU-06 |

Los cálculos de RF-01 siguen el escenario de la guía del Día 2 (pág. 3). Las variantes por edad y mascota del catálogo y de la especificación de referencia quedan fuera de ese escenario.

## 2. Requisitos no funcionales

Estos requisitos describen condiciones de calidad que deberá cumplir la aplicación. La clasificación FURPS+ y los identificadores siguen la guía del Día 2 (pág. 3). La última columna propone comprobaciones para cuando exista la aplicación.

| ID | Categoría FURPS+ | Condición de aceptación | Comprobación prevista |
| --- | --- | --- | --- |
| RNF-01 | Rendimiento | La calculadora deberá cargar en menos de 1,2 segundos en una conexión móvil 3G. | Simular 3G en el navegador, registrar el perfil utilizado y medir desde el inicio de la navegación hasta que el formulario admita datos. Una medición de 1,2 s o más incumple el umbral. |
| RNF-02 | Usabilidad y accesibilidad | La interfaz deberá cumplir WCAG 2.1 nivel AA, ofrecer un modo de alto contraste y permitir la navegación por teclado. | Revisar los criterios A y AA aplicables. Como comprobación práctica, recorrer la calculadora con el teclado, activar el alto contraste y obtener un resultado con el foco visible durante el recorrido. |
| RNF-03 | Fiabilidad | El checkout deberá registrar el pedido y descontar el stock dentro de una misma transacción ACID en SQLite. El stock deberá permanecer en cero o por encima. | Con 1 unidad y 2 compras simultáneas de esa unidad, deberá confirmarse exactamente 1 pedido y quedar el stock en 0. Si falla la operación antes de confirmarse la transacción, deberán conservarse el stock y el número de pedidos previos. |
| RNF-04 | Funcionalidad · seguridad | Las direcciones personales de envío deberán almacenarse cifradas en reposo como medida de protección de datos prevista por la guía. | Guardar una dirección ficticia y consultar directamente el registro en SQLite. El campo deberá contener el valor cifrado y la lectura autorizada desde la aplicación deberá recuperar la dirección original. |

## 3. Historias de usuario y criterios de aceptación

Se desarrollan las tres historias del Sprint 1 con el texto y la estimación del tablero. Los escenarios describen resultados esperados para su futura validación.

### HU-01 · Calculadora de 72 horas · 5 PH

**Como** ciudadano responsable de un hogar, **quiero** introducir el número de adultos, niños y ancianos en una calculadora de 72h **para** conocer exactamente cuántos litros de agua (3 L/persona/día) y raciones calóricas (2.000 kcal/día) necesito.

~~~gherkin
Escenario: Calcular provisiones para cuatro personas durante tres días
  Dado que el hogar tiene 2 adultos, 1 niño y 1 anciano
  Y el periodo de autonomía es de 3 días
  Cuando el ciudadano solicita el cálculo
  Entonces la calculadora muestra 36 litros de agua y 24.000 kcal
  Y recomienda el Kit 72h Familiar con su precio y la opción de añadirlo al carrito
~~~

### HU-02 · Catálogo por categorías · 3 PH

**Como** ciudadano que busca suministros, **quiero** explorar un catálogo rápido y segmentado en 4 categorías certificadas (*Kit 72h Familiar*, *Kit Médico/Trauma*, *Kit Blackout Energético*, *Mochila Go Bag*) **para** elegir el equipamiento adecuado sin perder tiempo.

~~~gherkin
Escenario: Localizar un kit entre las cuatro categorías
  Dado que el catálogo contiene al menos un kit de cada categoría
  Cuando el ciudadano abre el catálogo
  Entonces encuentra las categorías Familiar 72h, Médico/Trauma, Blackout Energético y Mochila Go Bag
  Cuando selecciona Médico/Trauma
  Entonces la lista muestra al menos un kit médico y todos los kits visibles pertenecen a esa categoría
~~~

### HU-03 · Alto contraste y teclado · 2 PH

**Como** usuario navegando durante un apagón o con baja visión, **quiero** activar un modo de alto contraste WCAG 2.1 AA y navegar con teclado **para** consultar y adquirir kits con total accesibilidad.

~~~gherkin
Escenario: Consultar un kit con teclado en modo de alto contraste
  Dado que el catálogo está abierto en el modo de presentación habitual
  Cuando el usuario llega con Tab al control de alto contraste y lo activa con el teclado
  Entonces se aplica el modo de alto contraste
  Cuando continúa con el teclado hasta un kit y abre su ficha
  Entonces puede consultar la ficha con el alto contraste activo
  Y el foco es visible en cada control recorrido
~~~

**Revisión INVEST.** La calculadora puede evaluarse con un hogar de ejemplo, el catálogo con kits de muestra y la accesibilidad con una vista de prueba. Esto permite revisar cada historia de manera independiente. El diseño de los controles es negociable. El valor para el usuario figura en la cláusula «para» de cada historia. El tablero estima su esfuerzo en 5, 3 y 2 PH. Cada escenario acota una tarea pequeña y establece un resultado observable. El recorrido de HU-03 comprueba parte de RNF-02; la revisión completa de WCAG 2.1 AA queda prevista en la sección 2.

## 4. Matriz de trazabilidad de requisitos (RTM)

Cada fila enlaza un requisito con una historia del [tablero](tablero.md), el componente que deberá satisfacerlo y la prueba que permitirá comprobarlo. Las rutas y los nombres de las pruebas son propuestas de diseño. Todas las pruebas figuran como planificadas.

| Requisito | Historia | Componente y archivo previstos | Prueba automatizada prevista y resultado esperado |
| --- | --- | --- | --- |
| RF-01 | HU-01 | CalculadoraServicio en `app/services/calculadora.py` y formulario en `app/templates/calculadora.html` | `tests/test_calculadora.py::test_hogar_cuatro_personas` comprobará 36 L, 24.000 kcal y la recomendación del kit con precio y opción de compra. |
| RF-02 | HU-02 | CatalogoServicio en `app/services/catalogo.py` | `tests/test_catalogo.py::test_categorias_y_filtro` comprobará las cuatro categorías y que el filtro Médico/Trauma devuelva únicamente kits médicos. |
| RF-03 | HU-04, HU-05 | CarritoServicio en `app/services/carrito.py` y PedidoServicio en `app/services/pedidos.py` | `tests/test_pedidos.py::test_validacion_de_stock` cubrirá el cambio de cantidad y la confirmación. Un pedido válido descontará las unidades una sola vez y uno sin existencias suficientes será rechazado. |
| RF-04 | HU-07 | InventarioServicio en `app/services/inventario.py` | `tests/test_alerta.py::test_reserva_por_alerta_roja` comprobará que un kit bloqueado conserve sus unidades reservadas para Protección Civil tras un intento de compra individual. |
| RF-05 | HU-06 | FichaServicio en `app/services/ficha.py` | `tests/test_ficha.py::test_descarga_ficha_tras_confirmacion` comprobará que el pedido confirmado inicie la descarga de un PDF legible sin conexión con los consejos de 72 horas. |
| RNF-01 | HU-01, HU-02¹ | Vista de calculadora en `app/templates/calculadora.html` | `tests/test_rendimiento.py::test_calculadora_lista_en_3g` medirá la carga hasta que el formulario admita datos y exigirá menos de 1,2 s bajo el perfil 3G registrado. |
| RNF-02 | HU-03 | Plantilla común en `app/templates/base.html` y estilos en `app/static/accesibilidad.css` | `tests/test_accesibilidad.py::test_contraste_y_teclado` comprobará activación por teclado, contraste y foco visible. Se complementará con la revisión de criterios WCAG de la sección 2. |
| RNF-03 | HU-05 | PedidoServicio en `app/services/pedidos.py` y persistencia SQLite en `app/models/pedido.py` | `tests/test_transacciones.py::test_ultima_unidad_concurrente` exigirá una sola confirmación. `tests/test_transacciones.py::test_reversion_de_pedido` comprobará que un fallo revierta tanto el pedido como la modificación de stock. |
| RNF-04 | HU-08 | Protección de direcciones en `app/services/privacidad.py` | `tests/test_privacidad.py::test_direccion_cifrada_en_reposo` comprobará con una dirección ficticia que el registro contiene el valor cifrado y que la lectura autorizada recupera el original. |

¹ El tablero del Día 1 asocia RNF-01 al catálogo (HU-02). Se conserva ese vínculo histórico. La guía del Día 2 fija el umbral de 1,2 s para la **calculadora**, por lo que la prueba de aceptación se vincula a HU-01.
