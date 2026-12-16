# Secuencia de compra · rescEU-Kit

```mermaid
sequenceDiagram
    actor C as Comprador
    participant V as Navegador
    participant H as Aplicación HTTP
    participant S as Servicio de pedidos
    participant D as SQLite
    C->>V: Preparar carrito público
    opt Sin sesión
        V->>H: Registro o inicio de sesión
        H->>D: Validar cuenta y crear sesión
        H-->>V: Cookie HttpOnly
    end
    C->>V: Confirmar selección y pago simulado
    V->>H: POST /api/pedidos con solicitud única
    H->>D: Verificar sesión vigente
    break Sesión inválida
        H-->>V: 401 y solicitar acceso
    end
    H->>S: Validar carrito, dirección y pago
    alt Entrada inválida o pago rechazado
        S-->>H: Error de validación o pago
        H-->>V: 400 o 409, conservar carrito
    else Pago autorizado
        S->>D: BEGIN IMMEDIATE y buscar solicitud
        alt Solicitud ya registrada
            D-->>S: Pedido anterior
            S-->>H: Misma referencia o error por datos distintos
        else Solicitud nueva
            S->>D: Verificar zona, titular y dirección del bono, bloqueo y unidades
            alt Alerta, bono inválido, stock insuficiente o fallo
                S->>D: ROLLBACK
                S-->>H: Error de negocio o técnico
            else Operación válida
                S->>D: Descontar stock y guardar pedido y líneas
                S->>D: COMMIT
                S-->>H: Referencia y total
            end
        end
        H-->>V: Recibo o motivo de rechazo
        opt Pedido confirmado
            V->>V: Vaciar carrito y abrir recibo
            V->>H: GET /pedido/{id}
            H->>D: Verificar titular y leer precios y cantidades registrados
            H-->>V: Resumen de compra
            V->>H: GET /ficha/{id}
            H->>D: Verificar titular y leer el mismo pedido
            H-->>V: Factura y guía familiar en PDF
            V-->>C: Mostrar resumen y descargar PDF
        end
    end
```

Una alerta activa devuelve 423 y la falta de existencias devuelve 409. En la transacción se revierte también cualquier descuento de stock o canje de bono previo al fallo. Recargar el resumen permite consultar la referencia sin volver a confirmar la compra.

## Anexo histórico del Día 3

El siguiente modelo conserva el diseño conceptual de la fase inicial. La versión evaluable está representada arriba. La reserva temporal con TTL, los proveedores, los ámbitos territoriales adicionales y la pasarela externa son alternativas de aquel diseño.

La reserva temporal de 15 minutos y el despacho masivo forman parte del diseño de referencia. La compra simulada confirma las existencias en la transacción SQLite.

```mermaid
sequenceDiagram
    autonumber
    actor Ciudadano
    participant VC as VistaCheckout
    participant CA as ControladorAlerta
    participant SI as ServicioInventario
    participant PP as PasarelaPago
    participant SN as ServicioNotificaciones

    Ciudadano->>VC: enviar_pedido(carrito, codigo_postal)
    VC->>CA: verificar_alerta_roja(codigo_postal)

    alt Alerta Roja ACTIVA en zona (ERCC)
        CA-->>VC: HTTP 423 Locked (alerta_roja=True, instrucciones)
        VC-->>Ciudadano: mostrar_pantalla_civica_alerta_roja()
    else Operación Normal (Alerta Roja = False)
        CA-->>VC: zona_habilitada (OK)
        VC->>SI: verificar_y_bloquear_temporal(items, ttl=900s)

        alt Stock insuficiente en almacén
            SI-->>VC: StockInsuficienteError(sku, disponible)
            VC-->>Ciudadano: notificar_stock_insuficiente()
        else Stock disponible y reservado temporalmente (15 min)
            SI-->>VC: stock_confirmado(lock_id)
            VC->>PP: procesar_cobro(total_eur, datos_pago)

            alt Pago rechazado o TTL de 15 min expirado
                PP-->>VC: cobro_fallido(motivo)
                VC->>SI: liberar_reserva_temporal(lock_id)
                SI-->>VC: stock_liberado
                VC-->>Ciudadano: mostrar_error_pago_y_reintentar()
            else Cobro exitoso
                PP-->>VC: cobro_exitoso(tx_id)
                VC->>SI: confirmar_descuento_acid(items, pedido_id)
                SI-->>VC: reserva_definitiva_ok(OrderPlacedEvent)
                VC->>SN: emitir_ficha_resiliencia_pdf(hogar, pedido_id)
                SN-->>VC: ficha_pdf_generada(url_descarga)
                VC-->>Ciudadano: confirmar_pedido_con_exito(pedido_id, url_descarga)
            end
        end
    end
```
