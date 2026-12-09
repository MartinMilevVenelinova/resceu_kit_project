# Autoevaluación E2 · Revisión del 9 de diciembre de 2026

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
