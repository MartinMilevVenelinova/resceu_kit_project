# rescEU-Kit · Especificación de requisitos del software

**Especificación final del caso práctico 1 · UF2406 E2.** Se aplican los requisitos de las páginas 1 y 2 del examen. El [plan Scrum](../README.md) y el [tablero inicial](tablero.md) conservan la estimación de las ocho historias.

## 1. Requisitos funcionales

| ID | Comportamiento requerido | Comprobación prevista | Historia |
| --- | --- | --- | --- |
| RF-01 · Calculadora de 72 horas | El ciudadano podrá introducir la composición de su hogar y los días de autonomía. Para el ejercicio, el sistema calculará 3 litros de agua y 2.000 kcal por persona y día y recomendará un kit familiar. | Con 4 personas y 3 días, la pantalla deberá mostrar 36 L y 24.000 kcal, junto con el precio del kit recomendado y la opción de añadirlo al carrito. | HU-01 |
| RF-02 · Catálogo | El ciudadano podrá consultar los kits agrupados en cuatro categorías. | El catálogo deberá mostrar Kit 72h Familiar, Kit Médico/Trauma, Kit Blackout Energético y Mochila de Evacuación Rápida (Go Bag). Al elegir una categoría se podrán consultar sus kits. | HU-02 |
| RF-03 · Carrito y checkout | El comprador podrá añadir kits, modificar cantidades y confirmar un pedido simulado. El sistema comprobará las existencias al cambiar la cantidad y antes de confirmar el pedido. | Con 1 unidad disponible, un intento de comprar 2 deberá indicar stock insuficiente. Si hay existencias para la cantidad solicitada, la confirmación deberá descontar esa cantidad una sola vez. | HU-04, HU-05 |
| RF-04 · Bloqueo por Alerta Roja | Protección Civil podrá bloquear la venta de cualquier kit, reservar sus existencias y registrar despachos prioritarios simulados. También podrá suspender entregas civiles por código postal. | Con la Alerta Roja aplicada a un kit médico que tiene stock, un comprador no podrá confirmar su compra. Las unidades bloqueadas seguirán reservadas para Protección Civil. | HU-07 |
| RF-05 · Ficha de emergencia | Al completar un pedido, el sistema facilitará al comprador la descarga automática de una Ficha de Resiliencia en PDF con consejos de supervivencia familiar para 72 horas. | Tras confirmar un pedido, el comprador deberá recibir un PDF que pueda abrir y consultar sin conexión. | HU-06 |

Los cálculos de RF-01 siguen el escenario de la guía del Día 2 (pág. 3). El criterio general de la prueba E2 es el predeterminado. El modo opcional por edades del Día 4 aplica 2.000, 1.600 y 1.800 kcal diarias a adultos, niños y mayores. En ambos modos cada mascota añade 1,5 L al día y cada lactante, ya incluido en niños, añade 1 L. La API admite el indicador booleano `perfiles`. Por compatibilidad, si se omite y llegan mascotas o lactantes en cantidad positiva, se aplica el cálculo del Día 4. La interfaz envía su elección al módulo de cálculo local.

## 2. Requisitos no funcionales

Estos requisitos describen condiciones de calidad que deberá cumplir la aplicación. La clasificación FURPS+ y los identificadores siguen la guía del Día 2 (pág. 3). La última columna define el criterio de verificación.

| ID | Categoría FURPS+ | Condición de aceptación | Comprobación prevista |
| --- | --- | --- | --- |
| RNF-01 | Rendimiento | La calculadora deberá cargar en menos de 1,2 segundos en una conexión móvil 3G. | Simular 3G en el navegador, registrar el perfil utilizado y medir desde el inicio de la navegación hasta que el formulario admita datos. Una medición de 1,2 s o más incumple el umbral. |
| RNF-02 | Usabilidad y accesibilidad | La interfaz deberá cumplir WCAG 2.1 nivel AA, ofrecer un modo de alto contraste y permitir la navegación por teclado. | Revisar los criterios A y AA aplicables. Como comprobación práctica, recorrer la calculadora con el teclado, activar el alto contraste y obtener un resultado con el foco visible durante el recorrido. |
| RNF-03 | Fiabilidad | El checkout deberá registrar el pedido y descontar el stock dentro de una misma transacción ACID en SQLite. El stock deberá permanecer en cero o por encima. | Con 1 unidad y 2 compras simultáneas de esa unidad, deberá confirmarse exactamente 1 pedido y quedar el stock en 0. Si falla la operación antes de confirmarse la transacción, deberán conservarse el stock y el número de pedidos previos. |
| RNF-04 | Funcionalidad · seguridad | Las direcciones personales de envío deberán almacenarse cifradas en reposo como medida de protección de datos prevista por la guía. | Guardar una dirección ficticia y consultar directamente el registro en SQLite. El campo deberá contener el valor cifrado y la lectura autorizada desde la aplicación deberá recuperar la dirección original. |

## 3. Historias de usuario y criterios de aceptación

Cada historia incluye un resultado observable. Los puntos de historia (PH) corresponden a la estimación del tablero.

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


### HU-04 · Cantidades del carrito · 5 PH

**Como** comprador, **quiero** modificar y quitar unidades antes de pagar **para** conocer el importe de mi selección.

~~~gherkin
Escenario: Recalcular dos unidades y respetar las existencias
  Dado que quedan dos kits familiares de 120,00 euros antes de IVA
  Y tengo una unidad en el carrito sin bono
  Cuando cambio la cantidad a dos
  Entonces el contador indica dos y el total es 290,40 euros
  Cuando intento cambiar la cantidad a tres
  Entonces se mantienen dos unidades y aparece el aviso de stock
~~~

**Ampliación de la práctica.** El catálogo, el plan y la edición del carrito permanecen abiertos. El formulario de compra, las dos rutas de confirmación y la validación del bono requieren sesión. La aplicación comprueba el titular de cada nuevo pedido y de su PDF. El aviso de la calculadora es informativo. El gestor autoriza el bono para una cuenta y una dirección. Estos controles amplían HU-04, HU-05, HU-06 y HU-08 y se prueban en `tests/test_http.py`.

### HU-05 · Confirmación atómica · 8 PH

**Como** comprador, **quiero** que el servidor confirme mi pedido una sola vez **para** evitar duplicados cuando se interrumpe la conexión.

~~~gherkin
Escenario: Recuperar la respuesta de una compra ya confirmada
  Dado que se ha confirmado la última unidad de un kit
  Cuando reenvío la misma solicitud con los mismos datos
  Entonces recibo la referencia y el total originales
  Y la base conserva un pedido y cero unidades disponibles
~~~

### HU-06 · Guía imprimible · 3 PH

**Como** integrante del hogar, **quiero** guardar mi factura y plan familiar **para** consultarlos sin conexión.

~~~gherkin
Escenario: Obtener la ficha tras una compra
  Dado que he introducido una dirección ficticia y un pago autorizado
  Cuando se confirma mi pedido
  Entonces se inicia la descarga del PDF con factura y plan familiar
  Y al recargar el recibo puedo volver a descargarlo con el mismo importe
~~~

### HU-07 · Prioridad de Protección Civil · 5 PH

**Como** gestor de Protección Civil, **quiero** reservar un kit y registrar su envío prioritario **para** disponer de existencias durante una alerta.

~~~gherkin
Escenario: Despachar parte del inventario reservado
  Dado que el gestor ha reservado seis kits para apagones
  Cuando un ciudadano intenta confirmar una unidad
  Entonces la compra se rechaza con HTTP 423
  Cuando el gestor despacha dos unidades y desactiva la alerta
  Entonces quedan cuatro unidades disponibles para venta individual
~~~

### HU-08 · Privacidad y auditoría · 3 PH

**Como** responsable de la aplicación, **quiero** proteger las direcciones y registrar incidencias **para** investigar errores sin exponer los datos del hogar.

~~~gherkin
Escenario: Proteger los datos de una compra
  Dado un pedido confirmado con una dirección ficticia
  Cuando consulto el registro del pedido en SQLite
  Entonces la dirección está cifrada y se recupera con su clave
  Y el registro de la compra contiene el total y omite la dirección
~~~

**Criterio INVEST.** Cada historia se puede probar con un catálogo o pedido de muestra independiente. La presentación de los controles es negociable. El beneficiario y su objetivo expresan el valor. La estimación de 2 a 8 PH y el alcance de cada escenario acotan el trabajo y permiten verificarlo.

## 4. Matriz de trazabilidad de requisitos (RTM)

Los archivos de la tercera columna parten de `app/`. Las pruebas de la última columna se encuentran en `tests/`. Los recorridos de navegador tienen su evidencia en [verificación](verificacion.md).

| ID | Historias | Implementación | Evidencia |
| --- | --- | --- | --- |
| RF-01 | HU-01 | `services/calculadora.py`, `static/js/calculadora.js`, `templates/index.html` | `test_resceu.py::test_hogar_cuatro_personas` y `test_perfiles_opcionales_y_compatibilidad`. Comparación adicional entre Python y JavaScript. |
| RF-02 | HU-02 | `services/catalogo.py`, `static/js/interfaz.js`, `static/kits.json` | `test_resceu.py::test_catalogo_segmentado` y recorrido de fichas. |
| RF-03 | HU-04, HU-05 | `static/js/interfaz.js`, `services/pedidos.py`, `confirmacion.py` | `test_resceu.py::test_precio_y_descuento`, `test_http.py::test_confirmacion_muestra_el_pedido_guardado`. |
| RF-04 | HU-07 | `templates/admin.html`, `services/catalogo.py`, `static/js/admin.js` | `test_http.py::test_inventario_y_envio_prioritario`, `test_multiusuario.py::test_alerta_zonal_durante_dos_carritos_abiertos`. |
| RF-05 | HU-06 | `services/ficha.py`, `templates/confirmacion.html` | `test_resceu.py::test_ficha_pdf`. Descarga, lectura y cotejo de las dos páginas en navegador. |
| RNF-01 | HU-01, HU-02 | `templates/index.html`, `static/js/interfaz.js` | Medición de primera respuesta de la calculadora con red móvil simulada. |
| RNF-02 | HU-03 | `static/js/contraste.js`, `static/styles.css`, `templates/index.html` | Recorrido con teclado, contraste, revisión de anchos y análisis automático con axe-core. |
| RNF-03 | HU-05, HU-07 | `models/database.py`, `services/pedidos.py`, `services/catalogo.py` | `test_multiusuario.py::test_doce_compras_concurrentes`, `test_despachos_sobre_la_misma_reserva`, `test_resceu.py::test_fallo_de_escritura_revierte_pedido_y_stock`. |
| RNF-04 | HU-08 | `services/privacidad.py`, `utils/auditoria.py`, `services/bonos.py` | `test_resceu.py::test_direccion_cifrada`, `test_http.py::test_compra_registra_info_sin_direccion`. |
