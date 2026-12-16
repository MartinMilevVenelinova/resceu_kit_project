# Tablero Kanban · Cierre del Día 1

| Backlog | To Do | In Progress | Done |
| --- | --- | --- | --- |
| **HU-03** (2 PH): Modo Alto Contraste WCAG 2.1 AA y navegación por teclado (`RNF-02`) | **HU-01** (5 PH): Calculadora interactiva de necesidades 72h (`RF-01`) | *(Pendiente de inicio en Sprint 1 — Día 4)* | **T-01** (1 PH): Inicialización del repositorio Git, ramas `main`/`develop` y `.gitignore` |
| **HU-04** (5 PH): Carrito de compra y ajuste de cantidades con validación de stock (`RF-03`) | **HU-02** (3 PH): Catálogo segmentado en 4 categorías certificadas (`RF-02`, `RNF-01`) | | **T-02** (1 PH): Estructura modular en 3 capas (`app/models`, `app/services`, `app/templates`, `tests`, `logs`, `docs`) |
| **HU-05** (8 PH): Checkout simulado con transacciones ACID en SQLite (`RF-03`, `RNF-03`) | | | **T-03** (2 PH): Redacción de justificación Scrum y descomposición del Product Backlog |
| **HU-06** (3 PH): Descarga automática de Ficha de Resiliencia en PDF (`RF-05`) | | | |
| **HU-07** (5 PH): Panel administrativo de Bloqueo por Alerta Roja de Protección Civil (`RF-04`) | | | |
| **HU-08** (3 PH): Cifrado de datos RGPD, excepciones de dominio y auditoría en logs (`RNF-04`, UD7) | | | |

**11 tarjetas · 38 PH.** Backlog reúne 6 historias (26 PH), To Do reúne 2 (8 PH), In Progress está vacío y Done reúne 3 tareas (4 PH). HU-03 está planificada para el Sprint 1 y sigue en Backlog hasta que el equipo la seleccione para empezar.

Este tablero conserva la foto inicial de planificación. El cierre de las ocho historias, los escenarios Gherkin y los componentes entregados se documentan en la [matriz final](ers_fase2.md). Los resultados de la suite y sus límites se detallan en [verificación](verificacion.md).

## Historias de las tarjetas

| ID | Historia de usuario | Requisito del Día 1 | Sprint | Prioridad | PH | Estado |
| --- | --- | --- | --- | --- | ---: | --- |
| **HU-01** | **Como** ciudadano responsable de un hogar, **quiero** introducir el número de adultos, niños y ancianos en una calculadora de 72h **para** conocer exactamente cuántos litros de agua (3 L/persona/día) y raciones calóricas (2.000 kcal/día) necesito. | `RF-01` | Sprint 1 (MVP) | Must Have | **5** | `To Do` |
| **HU-02** | **Como** ciudadano que busca suministros, **quiero** explorar un catálogo rápido y segmentado en 4 categorías certificadas (*Kit 72h Familiar*, *Kit Médico/Trauma*, *Kit Blackout Energético*, *Mochila Go Bag*) **para** elegir el equipamiento adecuado sin perder tiempo. | `RF-02`, `RNF-01` | Sprint 1 (MVP) | Must Have | **3** | `To Do` |
| **HU-03** | **Como** usuario navegando durante un apagón o con baja visión, **quiero** activar un modo de alto contraste WCAG 2.1 AA y navegar con teclado **para** consultar y adquirir kits con total accesibilidad. | `RNF-02` | Sprint 1 (MVP) | Must Have | **2** | `Backlog` |
| **HU-04** | **Como** comprador, **quiero** añadir kits al carrito, modificar cantidades y ver la disponibilidad real en tiempo real **para** preparar mi pedido antes de confirmar la compra. | `RF-03` | Sprint 2 | Must Have | **5** | `Backlog` |
| **HU-05** | **Como** comprador, **quiero** completar un checkout simulado respaldado por transacciones ACID en SQLite **para** garantizar que no compro stock fantasma cuando hay alta demanda. | `RF-03`, `RNF-03` | Sprint 2 | Must Have | **8** | `Backlog` |
| **HU-06** | **Como** ciudadano que finaliza su compra, **quiero** descargar automáticamente la Ficha de Resiliencia en formato PDF **para** tener impresa o guardada offline la guía de supervivencia familiar de 72h. | `RF-05` | Sprint 2 | Should Have | **3** | `Backlog` |
| **HU-07** | **Como** gestor de Protección Civil, **quiero** congelar stock individual desde un panel de Alerta Roja **para** priorizar envíos masivos oficiales ante catástrofes declaradas. | `RF-04` | Sprint 3 | Must Have | **5** | `Backlog` |
| **HU-08** | **Como** responsable de sistemas y privacidad, **quiero** que los datos personales se almacenen cifrados (RGPD) y que los errores de negocio (`StockInsuficienteError`) queden auditados en fichero log **para** asegurar cumplimiento legal y trazabilidad. | `RNF-04`, UD7 | Sprint 3 | Should Have | **3** | `Backlog` |

## Evidencias de las tareas terminadas

- **T-01.** El commit inicial `e6b1a7d` contiene las reglas de exclusión. Desde la raíz, `git branch -v` muestra las ramas locales y `git log --oneline --all` muestra el historial.
- **T-02.** En PowerShell, `git ls-files app tests logs docs` enumera las seis carpetas con sus archivos de conservación y el tablero de documentación.
- **T-03.** El [plan Scrum](../README.md) recoge la justificación, los roles y el roadmap. Las ocho historias anteriores conservan el texto y la estimación del material de FASE1.
