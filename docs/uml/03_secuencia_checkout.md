# Día 3 · Secuencia del checkout

El tiempo avanza de arriba abajo. Cada bloque `alt` muestra posibles resultados de una decisión. La vista recibe el carrito, el servicio de pedidos coordina las comprobaciones de inventario y la pasarela simula el pago. El servicio de fichas interviene después de confirmar el pedido.

```mermaid
sequenceDiagram
    autonumber
    actor C as Ciudadano
    participant V as Vista de checkout
    participant S as Servicio de pedidos e inventario
    participant P as Pasarela simulada
    participant F as Servicio de fichas PDF

    C->>V: Confirmar compra del carrito
    V->>S: Validar cantidades, disponibilidad y bloqueo por alerta
    alt El carrito contiene un kit médico bloqueado
        S-->>V: Venta individual bloqueada
        V-->>C: Informar del bloqueo y detener la compra
    else Stock insuficiente para alguna línea
        S-->>V: Indicar kit y cantidad disponible
        V-->>C: Solicitar ajuste del carrito
    else Venta permitida y stock suficiente
        S-->>V: Devolver el total calculado
        V->>P: Solicitar autorización de pago simulada
        alt Pago rechazado
            P-->>V: Autorización denegada
            V-->>C: Informar del rechazo
        else Pago autorizado
            P-->>V: Autorización simulada concedida
            V->>S: Confirmar pedido con esa autorización
            S->>S: Iniciar transacción de escritura en SQLite
            S->>S: Revalidar alerta y stock de todas las líneas
            alt La venta sigue permitida y todas las escrituras tienen éxito
                S->>S: Descontar unidades y guardar pedido y líneas
                S->>S: Confirmar la transacción
                S-->>V: Pedido confirmado con su identificador
                V->>F: Generar ficha de resiliencia del pedido
                F-->>V: Entregar documento PDF
                V-->>C: Mostrar confirmación e iniciar descarga
            else Nueva alerta, falta de stock o fallo de escritura
                S->>S: Revertir la transacción completa
                S-->>V: Devolver el motivo del rechazo
                V-->>C: Informar de que el pedido no se ha confirmado
            end
        end
    end
```

**Por qué se comprueban dos veces las existencias.** Si dos personas intentan comprar la última unidad, ambas pueden verla disponible al abrir el checkout. La comprobación dentro de la transacción usa el stock vigente. Tras confirmarse el primer pedido, el segundo encontrará cero unidades. Si falla la escritura de cualquiera de sus líneas, se revierten todos los cambios de ese intento.

El recorrido enlaza carrito y checkout (RF-03), bloqueo de kits médicos seleccionados (RF-04), ficha PDF tras la confirmación (RF-05) e integridad transaccional (RNF-03). La autorización representa el pago simulado de la [ERS](../ers_fase2.md).
