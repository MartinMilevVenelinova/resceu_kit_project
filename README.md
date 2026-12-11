# rescEU-Kit

Aplicación de la evaluación E2 de UF2406 para calcular provisiones, comparar cuatro kits de emergencia y simular una compra con factura PDF.

**[Abrir la aplicación publicada](https://martinmilevvene.pythonanywhere.com/)** · **[Leer el README de la entrega completa](https://github.com/MartinMilevVenelinova/resceu_kit_project/blob/develop/README.md)**

El código de la web y las instrucciones de instalación están en la [rama develop](https://github.com/MartinMilevVenelinova/resceu_kit_project/tree/develop). Allí puedes consultar también el [manual de usuario](https://github.com/MartinMilevVenelinova/resceu_kit_project/blob/develop/docs/manual.md) y los [resultados de las pruebas](https://github.com/MartinMilevVenelinova/resceu_kit_project/blob/develop/docs/verificacion.md).

## Planificación original del Día 1

Planificación de una plataforma para consultar y adquirir kits de emergencia de 72 horas. La entrega de UD1 reúne el plan de trabajo, el repositorio local y el [tablero Kanban](docs/tablero.md).

## Por qué Scrum
Si cambia el contenido recomendado de un kit después de definir el catálogo, en cascada habría que revisar la especificación y el diseño antes de entregar la tienda completa. Con Scrum podemos enseñar primero el catálogo y la calculadora a quienes los van a usar. Lo que aprendamos en esa revisión servirá para ordenar el trabajo del siguiente sprint, mientras el carrito y las alertas siguen pendientes.

## Roles en esta práctica individual
Martín asume los tres papeles en momentos distintos. Como **Product Owner**, decide qué necesita primero el ciudadano y revisa el resultado. Como **Scrum Master**, ayuda a mantener el tablero al día y a resolver bloqueos. Como **desarrollador**, prepara la estructura y, en futuros sprints, construirá y probará cada incremento.

## Roadmap de tres sprints
Un sprint es un periodo de trabajo con un objetivo. El Día 1 se dedica a preparar el proyecto. Los puntos de historia (PH) comparan esfuerzo relativo, sin fijar una duración en días.

| Sprint | Qué podrá hacer el usuario al terminar | Historias | PH |
| --- | --- | --- | ---: |
| 1 · MVP | Calcular las necesidades de 72 h, consultar cuatro categorías de kits y navegar con teclado y alto contraste. | HU-01–03 | 10 |
| 2 · Compra | Ajustar cantidades, completar un checkout simulado con control de stock y descargar la ficha en PDF. | HU-04–06 | 16 |
| 3 · Protección Civil | Bloquear stock por Alerta Roja, proteger datos mediante cifrado y registrar excepciones en los logs. | HU-07–08 | 8 |

Las ocho historias suman 34 PH. Las tres tareas de preparación del Día 1 añaden 4 PH.

## Carpetas y ramas
En `app/`, `models/` se reserva para los datos, `services/` para las reglas, `templates/` para las plantillas y `static/` para recursos como estilos e imágenes. `tests/` alojará pruebas, `logs/` los registros locales y `docs/` la documentación. Los archivos vacíos `.gitkeep` permiten conservar las carpetas en Git.

`main` guarda las entregas estables y `develop` integra el trabajo del sprint. En el futuro, cada historia partirá de `develop` en una rama temporal. Por ejemplo, `feature/hu01-calculadora-72h` se integrará en `develop` tras revisarla y probarla. Al validar el incremento, se integrará en `main`.

## Decisiones pendientes para FASE2
| Tema | Referencia usada en el Día 1 | Cuestión que resolver |
| --- | --- | --- |
| Planificación | Tres sprints de la guía y del entregable | Contrastar el plan alternativo de cuatro sprints. |
| Arquitectura y persistencia | Carpetas de tres capas y mención de SQLite en HU-05 | Aclarar con el docente el alcance de la alternativa de microservicios y PostgreSQL antes de diseñar. |
| Numeración RNF | Identificadores originales en las historias del Día 1 | Acordar la correspondencia de identificadores antes de preparar la trazabilidad. |
| Cálculos de 72 h | HU-01 conserva las cifras de su enunciado | Confirmar la fórmula, unidades y tratamiento de adultos, niños y ancianos ante las diferencias entre versiones. |

La guía y el entregable PDF del Día 1 fijan el checklist. Los dos Markdown de FASE1 aportan el detalle de roles, historias y estimaciones. El nombre de la rama de ejemplo y el reparto individual de roles son propuestas de trabajo.
