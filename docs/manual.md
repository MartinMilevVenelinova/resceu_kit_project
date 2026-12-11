# Manual de usuario y mantenimiento · rescEU-Kit

## Calcular las provisiones

Abre la aplicación desde la dirección que aparece al ejecutar `run.py`. En **Composición del hogar**, introduce adultos, niños (incluidos los lactantes), mayores, mascotas y días. En el caso del entregable del Día 4, dos adultos, dos niños y una mascota durante tres días dan **40,5 L, 21.600 kcal y 1 botiquín**. Cada lactante añade un litro diario al agua del grupo. Si dejas el hogar vacío, el formulario pide corregirlo.

## Buscar un kit y hacer un pedido

1. Sigue la recomendación de la calculadora o abre **Catálogo**. El filtro permite ver, por ejemplo, solo los kits médicos. La ficha de cada artículo se puede abrir con el teclado.
2. Pulsa **Añadir al carrito**. En **Tu carrito** puedes cambiar las unidades o quitar un artículo. Los precios del catálogo incluyen IVA. El carrito muestra la base, el descuento del 15 % si validas un bono de familia numerosa, el IVA del ejercicio (21 %) y el total.
3. Introduce una dirección y un código postal ficticios. El gestor puede activar la Alerta Roja para ese código postal desde el panel. Con **Autorizado** y **Confirmar compra simulada**, se registra el pedido y se inicia la descarga. El enlace **Descargar factura de prueba y ficha PDF** permite recuperarla en esa misma pantalla. Guárdala para consultar el plan familiar sin conexión.
4. Para ensayar un rechazo, elige **Rechazado**. El carrito queda disponible para corregir y reintentar. Si cambió el inventario antes de confirmar, la vista muestra el motivo y actualiza la disponibilidad.

El carrusel cambia de kit cada diez segundos. Puedes pausarlo con el control situado junto a las flechas. Con movimiento reducido empieza en modo manual.

**Cómo probar el descuento.** En el panel local, el gestor confirma la revisión del título ficticio vigente y emite un bono para la dirección de entrega de prueba. En el carrito, introduce esa dirección y el código, y pulsa **Comprobar bono**. Es válido durante 24 horas y se consume al confirmar un único pedido. Cambiar la dirección exige volver a comprobarlo. Se puede retirar para comprar sin descuento.

**Contenido y cobertura.** Desde el catálogo, «Ver contenido y cantidades» abre una ficha por producto. La ficha familiar detalla seis botellas de 1,5 L y el desglose de las 6.000 kcal de demostración. La calculadora compara el agua y la energía con el contenido del carrito y contabiliza el botiquín por separado. El icono de la cabecera abre la página del pedido. El carrito y la última composición válida del hogar se conservan al recargar la misma pestaña.

**Ejemplo de precio.** Dos kits familiares de 120,00 € antes de IVA suman 240,00 €. El descuento de familia numerosa es 36,00 €. Sobre los 204,00 € restantes se añaden 42,84 € de IVA. El total simulado es **246,84 €**.

## Teclado, móvil y alto contraste

Pulsa Tab al abrir la página para usar **Saltar al contenido**. Con Tab recorres campos, enlaces y botones. Con Enter activas enlaces y botones. **Alto contraste** alterna la paleta con fondo negro y texto amarillo. La preferencia se conserva en ese navegador cuando el almacenamiento local está disponible.

## Reservar inventario para Protección Civil

Abre `/admin` en la misma dirección del servidor. Introduce la clave temporal que aparece en la consola al arrancar. Selecciona el kit médico y **Reservar para Protección Civil**. La venta individual de ese kit queda bloqueada, incluidas las compras que ya lo tenían en el carrito. **Liberar para venta individual** devuelve a la venta sus unidades. La clave cambia al reiniciar el servidor y la reserva se conserva en SQLite.

## Mantenimiento local

| Elemento | Ubicación y uso |
| --- | --- |
| Datos iniciales | `app/static/kits.json` contiene los cuatro kits de muestra y precios en céntimos. La inicialización añade artículos ausentes y conserva las existencias de artículos previos. |
| Pedidos y clave | `instance/resceu.db` guarda pedidos, líneas y stock. La dirección se cifra con Fernet. `instance/direcciones.key` guarda la clave local en un archivo separado. Para trasladar la instalación, detén el servidor y copia ambos archivos juntos. Conserva su acceso restringido al usuario del equipo. |
| Registros | `logs/resceu_sistema.log` recoge compras y alertas (INFO), rechazos de negocio (WARNING) y fallos inesperados (ERROR). Rotación a 1.000.000 bytes y hasta tres copias. |
| Módulos | `app/main.py` atiende HTTP, `app/services/` aplica las reglas y `app/models/` gestiona los datos. Los tests usan directorios temporales independientes. |
| Reintentos | Una misma solicitud repetida con el mismo carrito recupera el recibo previo. SQLite confirma el pedido, sus líneas y el descuento de stock juntos, o revierte la operación. |

Si el navegador no conecta, comprueba que la consola de `run.py` siga abierta y que utilizas el puerto 8000. Si falta la clave de un inventario existente, restaura la copia correspondiente. Las instrucciones de instalación y los comandos de prueba figuran en el [README](../README.md).
