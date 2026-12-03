# rescEU-Kit · Especificación de requisitos del software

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
