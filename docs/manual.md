# Manual de usuario y mantenimiento · rescEU-Kit

## Calcular las provisiones

Abre [la calculadora](https://martinmilevvene.pythonanywhere.com/#calculadora) o elige **Calculadora** en la tienda local. Introduce adultos, niños, mayores y días. Hay dos criterios de energía.

| Criterio | Ejemplo de tres días | Agua | Energía |
| --- | --- | ---: | ---: |
| General, predeterminado del examen | Dos adultos, un niño y un mayor | 36 L | 24.000 kcal |
| Por edades | Dos adultos, un niño y un mayor | 36 L | 22.200 kcal |
| Por edades, ejemplo del Día 4 | Dos adultos, dos niños y una mascota | 40,5 L | 21.600 kcal |

En ambos modos los lactantes se cuentan dentro de los niños. Cada lactante añade un litro diario y cada mascota, 1,5 litros diarios. El cálculo es una estimación académica. Si recuperas un hogar de la versión anterior, se conserva su cálculo por edades. Selecciona **General** para aplicar las cantidades del examen.

## Buscar un kit y hacer un pedido

1. Sigue la recomendación de la calculadora o abre **Catálogo**. El filtro permite ver, por ejemplo, solo los kits médicos. La ficha de cada artículo se puede abrir con el teclado.
2. Pulsa **Añadir al carrito**. En **Tu carrito** puedes cambiar las unidades o quitar un artículo. Los precios del catálogo incluyen IVA. El carrito muestra la base, el descuento del 15 % si validas un bono de familia numerosa, el IVA del ejercicio (21 %) y el total.
3. Pulsa **Iniciar sesión** o **Crear cuenta**. Elige un alias ficticio de 3 a 32 caracteres y una contraseña de prueba de 12 a 128 caracteres. Repite la contraseña al registrarte. Volverás al carrito con los artículos elegidos. La práctica no permite recuperar contraseñas.
4. Introduce una dirección y un código postal ficticios. El gestor puede activar la Alerta Roja para ese código postal desde el panel. Con **Autorizado** y **Confirmar compra simulada**, se registra el pedido y se inicia la descarga. El enlace **Descargar factura y plan familiar de 72 horas (PDF)** permite recuperarla en esa misma pantalla. La primera página contiene la factura y la segunda permite anotar contactos, un punto de encuentro y la fecha de revisión del kit.
5. Para ensayar un rechazo, elige **Rechazado**. El carrito queda disponible para corregir y reintentar. Si cambió el inventario antes de confirmar, la vista muestra el motivo y actualiza la disponibilidad.

En **Mi cuenta** puedes volver a abrir los diez últimos pedidos y recuperar sus PDF. Cierra la sesión al terminar, especialmente en un dispositivo compartido. Se vacían el formulario, el carrito y los datos del hogar. La sesión caduca a las ocho horas.

El carrusel cambia de kit cada diez segundos. Puedes pausarlo con el control situado junto a las flechas. Con movimiento reducido empieza en modo manual.

**Cómo probar el descuento.** Si la calculadora incluye tres o más niños, verás un aviso informativo. Cualquier familia con bono puede usarlo desde el carrito. En el panel local, el gestor confirma la revisión del título ficticio vigente y emite un bono para el usuario registrado y la dirección de entrega de prueba. El gestor facilita el código al comprador. Desde la cuenta autorizada, abre el carrito y pulsa **Introducir bono**. Introduce esa dirección y el código, y pulsa **Comprobar bono**. Es válido durante 24 horas y se consume al confirmar un único pedido. Cambiar la dirección exige volver a comprobarlo. Se puede retirar para comprar sin descuento.

**Contenido y cobertura.** Desde el catálogo, «Ver contenido y cantidades» abre una ficha por producto. La ficha familiar detalla seis botellas de 1,5 L y el desglose de las 6.000 kcal de demostración. La calculadora compara el agua y la energía con el contenido del carrito y contabiliza el botiquín por separado. El icono de la cabecera abre la página del pedido. El carrito y la última composición válida del hogar se conservan al recargar la misma pestaña.

**Ejemplo de precio.** Dos kits familiares de 120,00 € antes de IVA suman 240,00 €. El descuento de familia numerosa es 36,00 €. Sobre los 204,00 € restantes se añaden 42,84 € de IVA. El total simulado es **246,84 €**.

## Teclado, móvil y alto contraste

Pulsa Tab al abrir la página para usar **Saltar al contenido**. Con Tab recorres campos, enlaces y botones. Con Enter activas enlaces y botones. **Alto contraste** alterna la paleta con fondo negro y texto amarillo. La preferencia se conserva en ese navegador cuando el almacenamiento local está disponible.

## Reservar inventario para Protección Civil

1. Abre [el panel local](http://127.0.0.1:8000/admin). Introduce la clave de la consola y pulsa **Consultar inventario**. Verás unidades en venta, unidades reservadas y las zonas con entregas suspendidas.
2. En **Alerta Roja**, elige el ámbito de kit y **Activar alerta**. Pulsa **Aplicar cambio**. La reserva bloquea la venta individual del kit seleccionado, incluso si ya estaba en un carrito. El ámbito de zona suspende las entregas civiles al código postal indicado.
3. En **Envío prioritario**, elige un kit reservado, la cantidad y el código postal. **Registrar envío simulado** descuenta existencias y añade una fila al historial. Por ejemplo, reservar seis kits y enviar dos deja cuatro en reserva.
4. Selecciona el mismo ámbito y **Desactivar alerta** para liberar las unidades restantes o reabrir la zona. Pulsa **Actualizar inventario** para ver cambios de otros gestores. Termina con **Cerrar sesión**.

La clave local cambia al reiniciar. En el despliegue, el gestor configura su propia clave privada en el servidor. Las reservas se conservan en SQLite.

## Privacidad de la demostración

Usa direcciones ficticias. Los números de tarjeta se validan en el navegador. La dirección del pedido se cifra y el código postal civil interviene en la comprobación de alertas y en la huella de la solicitud. Los destinos de los despachos simulados quedan en el historial del gestor. Un bono caducado ya no se puede usar y se depura al emitir otro. Los recibos nuevos se limitan a la cuenta del comprador. Conserva en privado los enlaces anteriores al registro, que siguen dando acceso a sus fichas.

En el pie de la tienda, **Privacidad y datos del navegador** permite borrar el hogar y el carrito de la pestaña, las preferencias de contraste y los datos del formulario. Para retirar los datos de una instalación de prueba, el responsable debe gestionar por separado el almacén, las copias y los registros del servidor.

## Mantenimiento local

| Elemento | Ubicación y uso |
| --- | --- |
| Datos iniciales | `app/static/kits.json` contiene los cuatro kits de muestra y precios en céntimos. La inicialización añade artículos ausentes y conserva las existencias de artículos previos. |
| Pedidos y clave | `instance/resceu.db` guarda pedidos, líneas y stock. La dirección se cifra con Fernet. `instance/direcciones.key` guarda la clave local en un archivo separado. Para trasladar la instalación, detén el servidor y copia ambos archivos juntos. Conserva su acceso restringido al usuario del equipo. |
| Registros | `logs/resceu_sistema.log` recoge compras y alertas (INFO), rechazos de negocio (WARNING) y fallos inesperados (ERROR). Rotación a 1.000.000 bytes y hasta tres copias. |
| Módulos | `app/main.py` atiende HTTP, `app/services/` aplica las reglas y `app/models/` gestiona los datos. Los tests usan directorios temporales independientes. |
| Reintentos | Una misma solicitud repetida con el mismo carrito recupera el recibo previo. SQLite confirma el pedido, sus líneas y el descuento de stock juntos, o revierte la operación. |

Si el navegador no conecta, comprueba que la consola de `run.py` siga abierta y que utilizas el puerto 8000. Si falta la clave de un inventario existente, restaura la copia correspondiente. Las instrucciones de instalación y los comandos de prueba figuran en el [README](../README.md).
