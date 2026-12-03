# Día 3 · Casos de uso de rescEU-Kit

El ciudadano calcula sus provisiones, consulta kits y compra. El administrador mantiene el almacén. El coordinador de Protección Civil puede reservar kits médicos para envíos prioritarios mediante una Alerta Roja.

```mermaid
flowchart TD
    C["Ciudadano"]
    A["Administrador de almacén"]
    P["Coordinador de Protección Civil"]
    subgraph Sistema["rescEU-Kit"]
        Cal(["CU-01 Calcular provisiones de 72 h"])
        Cat(["CU-02 Consultar catálogo"])
        Com(["CU-03 Comprar kit"])
        Stock(["Verificar existencias"])
        Aviso(["Informar de bloqueo por alerta"])
        Pdf(["CU-05 Descargar ficha PDF"])
        Alerta(["CU-04 Activar Alerta Roja"])
        Bloq(["Bloquear venta individual de kits médicos seleccionados"])
        Inv(["Actualizar inventario"])
        Prov(["Gestionar proveedores"])
    end
    C --- Cal
    C --- Cat
    C --- Com
    C --- Pdf
    A --- Inv
    A --- Prov
    P --- Alerta
    Com -.->|«include»| Stock
    Alerta -.->|«include»| Bloq
    Aviso -.->|«extend»| Com
    Pdf -.->|«extend»| Com
```

| Relación | Cómo leerla |
| --- | --- |
| Comprar kit → verificar existencias | La compra siempre incluye la comprobación de stock (RF-03). |
| Activar Alerta Roja → bloquear venta individual | La activación siempre bloquea la venta individual de los kits médicos seleccionados (RF-04). |
| Informar de bloqueo → comprar kit | El aviso amplía la compra cuando el carrito contiene un kit bloqueado. En ese caso se informa al ciudadano y se detiene la confirmación. |
| Descargar ficha PDF → comprar kit | La descarga automática se activa al confirmarse el pedido (RF-05). La condición es el éxito de la compra. |

Los identificadores RF corresponden a la [ERS de FASE 2](../ers_fase2.md). Inventario y proveedores proceden del paso 3.1 de la guía del Día 3.
