# Verificación de la entrega E2 de rescEU-Kit

## Ampliación de cuentas y bonos

La suite de 44 pruebas incluye el registro, la validación del alias, la caducidad y revocación de sesiones, el límite de intentos, el rechazo de compras anónimas, la separación de pedidos y facturas, el bono entre dos cuentas del mismo domicilio y la migración de la base anterior. La prueba de ocho unidades utiliza doce cuentas diferentes. Los reintentos de un pedido y el canje concurrente de un mismo bono utilizan la cuenta titular.

En Chrome local se verificaron registro, compra con dos kits familiares, cambio de dirección, descuento de 36 € antes del IVA, descarga, cierre de sesión y recuperación del pedido al volver a entrar. Se revisó el ancho de las vistas de invitado, registro, descuento y cuenta entre 320 y 1.280 px. Axe-core no detectó incidencias en esas cuatro vistas con las reglas WCAG 2.0 y 2.1 A/AA.

## Verificación del caso práctico 1 · 16 de diciembre de 2026

La matriz vigente está en [la especificación final](ers_fase2.md). Los apartados históricos registran versiones anteriores. El criterio general del examen fija 3 L y 2.000 kcal por persona y día. La variante por edades se selecciona expresamente en la interfaz.

| Bloque de la rúbrica | Evidencia actual |
| --- | --- |
| Ingeniería y requisitos (15) | [Scrum](../README.md), [tablero](tablero.md), ocho historias con Gherkin, cinco RF y cuatro RNF enlazados con sus componentes y pruebas. |
| UML (15) | [Casos de uso](uml/01_casos_de_uso.md), [clases](uml/02_clases_dominio.md) y [secuencia](uml/03_secuencia_checkout.md). Cada anexo identifica el modelo inicial. |
| Interfaz (20) | Chrome, calculadora, cuatro kits, compra de cinco unidades con bono, recibo y PDF por 455,63 €. En el panel se reservaron seis kits de apagón, se despacharon tres y se liberó el resto. |
| Calidad (15) | Black y Flake8 sobre aplicación, pruebas y arranque, con límite de 88 columnas y complejidad 10. |
| Pruebas (15) | 44 casos de pytest superados. Cobertura de sentencias de Python en `app/` del 94 %. Se verificaron también 648 combinaciones de cálculo entre Python y JavaScript, incluidas entradas inválidas. |
| Excepciones y registros (10) | Rechazo de pago, alerta, contacto y stock. Se verificaron INFO, WARNING y ERROR con un fallo inducido en un almacén temporal y se revisó que la dirección de prueba quedara fuera del registro. |
| Documentación (10) | [README](../README.md), [manual](manual.md), instalación, comandos de verificación, descripción de módulos y docstrings. |

### Comprobaciones complementarias

- **RNF-01.** Chrome local con perfil nuevo por ejecución, caché desactivada, ancho de 390 px, latencia de 150 ms y 750/250 kbit/s. Desde la navegación directa a `/#calculadora` hasta el primer resultado visible se midieron 849, 857 y 880 ms. El objetivo es inferior a 1.200 ms. El alojamiento público tiene su propia latencia.
- **RNF-02.** En Chrome se recorrieron el enlace de salto, el contraste y la ficha mediante teclado. Se verificó la ausencia de desplazamiento horizontal de página a 320, 390, 768 y 1280 px. La revisión de axe-core con reglas WCAG 2.0 y 2.1 A/AA terminó sin infracciones detectadas en los estados revisados de portada, alto contraste, ficha, calculadora, carrito, recibo y gestión. Queda abierta la evaluación manual completa con tecnologías de apoyo.
- **RNF-03.** Además de las compras simultáneas, dos despachos de cinco unidades compitieron por seis reservadas. Uno obtuvo HTTP 200 y otro 409. Quedó una unidad, con un único registro de envío.
- **RNF-04.** Dirección cifrada, datos de tarjeta locales, clave del gestor en memoria, retirada de datos de la pestaña, enlaces de pedido privados y cabecera de referencia restringida. Se usan exclusivamente datos ficticios. El ejercicio documenta controles técnicos, sin certificación jurídica de RGPD.
- **RF-05.** Se abrió el PDF generado tras el pago y se contrastaron el total y las dos páginas. La guía incluye lista de material, contactos, punto de encuentro y revisión de reservas.

Los comandos reproducibles de la suite figuran en el README. Las mediciones de navegador y la lectura del PDF se realizaron por separado, en una instancia desechable.

## Historial de verificaciones

## Revisión multiusuario del 11 de diciembre de 2026

Se probó el código de la web publicada (`fb8e7bc`) con cinco nuevos casos de integración. La suite local completa pasó **33 pruebas** con un **91 % de cobertura de sentencias en `app/`** (425 sentencias, 39 sin ejecutar). Black comprobó 24 archivos. Flake8 y `pip check` terminaron sin incidencias. Las cifras de las secciones posteriores pertenecen a revisiones anteriores.

| Escenario | Resultado observado |
| --- | --- |
| Doce compradores solicitan un botiquín cada uno con ocho disponibles | Ocho pedidos confirmados, cuatro rechazos por stock y cero unidades restantes. |
| Doce envíos simultáneos de la misma compra | Los doce recibieron la misma referencia. Se registraron un pedido, una línea y una unidad vendida. |
| Doce compras diferentes intentan canjear el mismo bono válido | Un único pedido con derecho al descuento. Los otros once recibieron el rechazo del bono. |
| Dos pedidos y reinicio del servidor sobre la misma base | Cada enlace recuperó sus artículos, importe y PDF. Las dos referencias eran distintas y el stock se conservó. |
| El gestor activa una alerta después de que dos hogares consulten el catálogo | Se bloqueó el pedido del código postal afectado. El del código vecino se confirmó. Tras liberar la zona se pudo completar también la primera compra. |

Los tres escenarios concurrentes se repitieron cinco veces adicionales con bases nuevas (180 solicitudes de compra). En cada ronda se cotejaron las respuestas HTTP con las filas de pedidos, las unidades vendidas y las existencias en SQLite. El comando para reproducir los cinco casos es `python -m pytest -v tests/test_multiusuario.py`.

**Recorridos en navegador.** Se ejecutó el mismo flujo con Chrome y WebKit, en cada caso con tres sesiones aisladas (dos compradores y un gestor), ventanas de compra de 1280 y 390 píxeles y datos temporales. Se probaron las cuatro fichas con sus imágenes, filtro, calculadora, contraste persistente, pausa por movimiento reducido, contador, aviso de alta y conservación del carrito tras recargar. En Chrome también se verificaron el avance a los diez segundos y la pausa manual con el reloj de prueba del navegador.

- Un hogar validó un bono para dos kits familiares. Al cambiar la dirección el total pasó de **246,84 €** a **290,40 €**. Al restaurar la dirección y validar el bono, el resumen y el PDF recogieron **240,00 €** de base, **36,00 €** de descuento y **42,84 €** de IVA. La tarjeta ficticia exigió los campos de prueba.
- Otro hogar intentó usar ese bono con su propia dirección y recibió un rechazo. Comprobados un pago denegado y una alerta postal, terminó la compra de una mochila con Apple Pay simulado por **59,29 €**. Los dos PDF descargados contenían la referencia, artículo e importe correspondientes. Al recargar cada recibo se conservó el total y al volver al carrito estaba vacío.
- Ambas ejecuciones terminaron sin excepciones de JavaScript. Firefox y Edge no llegaron a abrirse en el entorno de prueba. WebKit se ejecutó en Windows. Queda pendiente la comprobación en dispositivos iOS y la auditoría completa de accesibilidad.

**Web pública.** Se comprobaron la portada, el panel, el catálogo de cuatro kits, el filtro médico y la calculadora con el ejemplo de 40,5 L y 21.600 kcal. Se compararon el CSS, los tres módulos JavaScript y las cuatro imágenes publicados con la copia probada. Las compras, las alertas, el consumo de bonos y las pruebas concurrentes se ejecutaron con bases temporales locales. El alcance es funcional y no constituye una medición de la capacidad del alojamiento.

## Criterio de publicación acordado el 10 de diciembre

Los cuatro archivos titulados «Entregable» de rescEU-Kit concretan el tablero (Día 1), el modelo UML (Día 3), la interfaz y la calculadora (Día 4) y la compra transaccional en SQLite (Día 5). En los demás días se conserva la guía específica del proyecto. La calculadora utiliza las cantidades por perfil del entregable del Día 4. Dos adultos y dos niños con una mascota consumen, según la fórmula del ejercicio, 40,5 L y 21.600 kcal en tres días. Un lactante ya contabilizado entre los niños añade 3 L en ese periodo. El checkout comprueba las alertas por código postal y mantiene el bloqueo individual del kit médico. Los diagramas incluyen la reserva temporal y el despacho logístico como diseño de referencia.

La versión candidata supera 27 pruebas con cobertura del 87 % del paquete app. Se comprobaron el caso de la calculadora en Python y JavaScript, el dominio y el origen HTTPS, y el bloqueo de la zona de prueba con HTTP 423. La revisión siguiente documenta el estado anterior a esta decisión.

## Revisión del 10 de diciembre de 2026

Se cotejaron los entregables y criterios de las ocho guías E2 con el repositorio local en `develop`. La carpeta del curso contiene 16 PDF (204 páginas). Ocho son guías diarias, cinco son manuales didácticos UD4–UD8 y tres aportan el entregable inicial, la especificación general y el catálogo INVEST/RTM. Los talleres y cuestionarios de los manuales sirven de apoyo. Para evaluar el ejercicio se ha seguido la rúbrica de las guías diarias, conforme al criterio registrado en la ERS del proyecto. Los documentos complementarios contienen escenarios diferentes que requieren una decisión si también se exigen literalmente.

| Fase | Entregable y evidencia | Resultado de la revisión |
| --- | --- | --- |
| 1. Ciclo de vida | README, tablero y primeras revisiones Git | Justificación Scrum, tres sprints, cuatro columnas, ocho historias y tres tareas técnicas. Existen las ramas main y develop. |
| 2. Requisitos | [ERS de la práctica](ers_fase2.md) | Cinco RF, cuatro RNF, tres historias INVEST con Gherkin y matriz de trazabilidad. El escenario de la guía da 36 L y 24.000 kcal para cuatro personas y tres días. |
| 3. UML | [Diagramas](uml/) | Hay casos de uso con include y extend, clases con tipos y multiplicidades, y secuencia del checkout. Describen el alcance de la práctica con SQLite. |
| 4. Interfaz | Calculadora, catálogo, fichas, carrito y selector de contraste | En Chromium, con ventanas de 390 y 1280 px, funcionaron el selector de contraste por teclado, la apertura de la ficha con Enter, el aviso de alta, el contador, la compra con Apple Pay ficticio, la descarga y el recálculo. Sin errores de ejecución de JavaScript en esos recorridos. Queda abierta la evaluación completa de WCAG 2.1 AA. |
| 5. Calidad | Modelos, servicios y presentación | Black comprobó 21 archivos de aplicación, arranque y pruebas. Flake8 comprobó aplicación y arranque con línea máxima de 88 y complejidad máxima de 10, sin avisos. |
| 6. Pruebas | Pytest con fixtures y cobertura | 24 pruebas superadas. Cobertura de sentencias del paquete app del 86 % (372 sentencias, 52 sin ejecutar). |
| 7. Excepciones | Jerarquía de dominio y registro local | Se comprobaron entradas de los tres niveles requeridos en el fichero de log y la suite cubre rechazos y reversión del pedido. |
| 8. Documentación | README, manual, dependencias, autoevaluación e historial | El manifiesto de dependencias sigue siendo el de la instalación limpia del 9 de diciembre. pip check terminó correctamente. El commit con el mensaje exigido existe en develop, pero las mejoras posteriores están en el árbol de trabajo. |

**Rendimiento de la calculadora.** Se midió en Chrome local con perfil nuevo por ejecución, caché desactivada, ventana de 390 × 844 px, 150 ms de latencia y 750/250 kbit/s. El intervalo abarca desde el inicio de la navegación directa a `/#calculadora` hasta que aparecen el formulario y el primer resultado. Antes del ajuste se obtuvieron 1.279, 1.269 y 1.279 ms. Al anticipar la descarga del módulo de cálculo y diferir la imagen de portada, se obtuvieron 859, 833 y 826 ms. El objetivo de la guía es inferior a 1.200 ms. Estas mediciones corresponden al servidor local con red simulada.

### Diferencias entre los materiales que afectan a la entrega

| Materia | Guías y proyecto académico | Documentación complementaria |
| --- | --- | --- |
| Necesidades del hogar | Guía del Día 2, pág. 3. Cuatro convivientes durante tres días dan 36 L y 24.000 kcal. | Catálogo INVEST, págs. 2 y 4, y SRS, págs. 3 y 5. Hay perfiles de edad y mascotas. El MD de entrega del Día 4 añade lactantes. Incluso el catálogo, para dos adultos, un niño, un mayor y una mascota, da 36 L en el ejemplo, aunque su propia fórmula suma 40,5 L. |
| Persistencia y alerta | Guía del Día 2, pág. 3. Transacción ACID en SQLite y reserva del kit médico. | SRS, págs. 2–5, y catálogo INVEST, págs. 2–5. PostgreSQL, bloqueo en Redis durante 15 minutos, alerta territorial y reasignación de inventario por zona. El proyecto implementa una alerta por kit. |
| Entregas y uso sin conexión | Tres sprints en la guía y entregable del Día 1. El usuario puede guardar el PDF descargado. | El catálogo INVEST, pág. 5, organiza cuatro sprints y pide una PWA con calculadora y fichas disponibles sin conexión. La descarga de un PDF cubre solo parte de ese escenario. |

**Estado de publicación.** La revisión local de `develop` indica que el último commit de entrega es `b1ddb7d`; `main` apunta al trabajo del Día 1. Las fotos y las mejoras posteriores todavía deben incorporarse a la revisión que se publique. Además, el servidor valida el host local y el origen HTTP. Un despliegue público requiere configurar expresamente el dominio HTTPS y verificar allí un pedido ficticio con almacenamiento persistente.

## Evidencias de la versión del 9 de diciembre de 2026

Los puntos de la segunda columna son los pesos de la guía del Día 8. La calificación corresponde al docente.

| Unidad | Peso | Evidencia y resultado |
| --- | ---: | --- |
| UD1–2 · Plan y requisitos | 15 | [README](../README.md), [tablero del Día 1](tablero.md) y [ERS](ers_fase2.md). Ocho historias, tres tareas iniciales, cinco RF y cuatro RNF. |
| UD3 · UML | 15 | Tres diagramas en [docs/uml](uml/): actores, clases con multiplicidades y secuencia del checkout. |
| UD4 · Interfaz y calculadora | 20 | Chromium ejecutó el formulario, el filtro de cuatro categorías, el contraste persistente, el carrito y la descarga de la ficha. Comprobados anchos de 390 y 1280 px y apertura de la ficha del kit con teclado. Sin errores de JavaScript o de consola de la página en ese recorrido. |
| UD5 · Calidad | 15 | Presentación, dominio/persistencia y servicios separados. Se verificaron con el AST de Python las anotaciones en las firmas y los docstrings públicos de `app/` y `run.py`. Black dejó los 16 archivos de aplicación y arranque sin cambios. Flake8 finalizó con cero avisos (88 caracteres, complejidad máxima 10). |
| UD6 · Pruebas | 15 | Pytest ejecutó 21 casos con éxito: 14 de dominio e integración, 4 HTTP y 3 del modelo con fixture. Cobertura de sentencias de `app`: 84 % (321 sentencias, 52 sin ejecutar en la suite). |
| UD7 · Excepciones y logging | 10 | Excepciones específicas para stock, alerta, contacto y pago. Un pedido confirmado produjo INFO, una compra de kit bloqueado produjo WARNING y un error de escritura inducido en una base temporal produjo ERROR y respuesta HTTP 500. Los tres niveles se comprobaron en `logs/resceu_sistema.log`. |
| UD8 · Documentación y entrega | 10 | [Manual](manual.md), README, manifiesto de dependencias y esta revisión. Se instaló `requirements.txt` en un segundo entorno virtual vacío con Python 3.11.9 mediante las ruedas locales de las dependencias. `pip check` terminó sin conflictos y las 21 pruebas pasaron también en ese entorno. |

## Resultado de pruebas locales

```text
python -m pytest -v --cov=app --cov-report=term-missing tests
21 passed · TOTAL 321 sentencias, 52 sin ejecutar · cobertura 84 %

python -m black --check app run.py
16 files would be left unchanged.

python -m flake8 app run.py --max-line-length=88 --max-complexity=10 --statistics
Código de salida 0, sin avisos.
```

Comprobación adicional con la biblioteca estándar:

```text
python -m unittest discover -s tests -p test_resceu.py -v
Ran 14 tests — OK
python -m unittest discover -s tests -p test_http.py -v
Ran 4 tests — OK
```

En la prueba de concurrencia dos compradores solicitaron todo el stock restante del mismo kit. Solo uno pudo confirmar. En otra prueba se provocó un fallo al escribir la línea de un pedido: se comprobó que la base conservaba las existencias previas y que el pedido no aparecía registrado. Los tests crean sus propias bases temporales.

## De los requisitos al resultado

| Requisito | Implementación | Comprobación realizada |
| --- | --- | --- |
| RF-01 · Calculadora | `app/static/js/calculadora.js` y `app/services/calculadora.py` | 2 adultos, 1 niño, 1 mayor y 3 días devolvieron 36 L y 24.000 kcal. Hogar vacío y valores inválidos cubiertos en la suite. |
| RF-02 · Catálogo | `app/services/catalogo.py` y `app/static/js/interfaz.js` | Cuatro categorías y filtro Médico/Trauma con un resultado. |
| RF-03 · Compra | `app/services/pedidos.py` | Validación de cantidades, descuento e IVA, reintento sin doble cargo de stock y rechazo por existencias. |
| RF-04 · Alerta Roja | `app/services/catalogo.py` y `app/templates/admin.html` | El panel reservó un kit médico y una compra posterior devolvió HTTP 423. La liberación recuperó el stock. |
| RF-05 · Ficha PDF | `app/services/ficha.py` | Descarga desde Chromium y lectura del PDF generado. Comprobados el importe y el apartado de plan familiar. |
| RNF-01 · Rendimiento | Formulario, estilos y JavaScript locales | Formulario con el resultado visible a 1.029 ms en la última medición local de Chromium, ventana de 390 px, latencia simulada de 150 ms y 750/250 kbit/s. El umbral del ejercicio es inferior a 1.200 ms. Es una medición puntual. |
| RNF-02 · Accesibilidad | HTML semántico, enlace de salto, estilos de foco y selector de contraste | Comprobaciones de teclado, apertura de ficha y persistencia de contraste tras recarga. La evaluación integral de criterios WCAG 2.1 AA sigue pendiente. |
| RNF-03 · Integridad | `app/models/database.py` y `app/services/pedidos.py` | Concurrencia, reversión de todas las líneas y reintento idempotente verificados. |
| RNF-04 · Privacidad | `app/services/privacidad.py` y campo cifrado del pedido | La lectura directa del campo devuelve datos cifrados. Con la clave correcta se recuperó la dirección ficticia. Base, clave y log están excluidos de Git. |

Las rutas anteriores identifican el código real de la entrega. La matriz de la ERS conserva los nombres previstos durante la planificación.
