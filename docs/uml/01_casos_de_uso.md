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

## Modelo de referencia del entregable del Día 3

```mermaid
flowchart LR
    Ciudadano(["Ciudadano / Cabeza de Familia"])
    ERCC(["Gestor Protección Civil / ERCC"])
    Operador(["Operador Logístico / Admin Almacén"])
    Pasarela(["Pasarela de Pago Externa"])

    subgraph Sistema ["Plataforma rescEU-Kit (Sistema 72h)"]
        CU01(["CU-01: Calcular Reservas 72h"])
        CU02(["CU-02: Ver Catálogo y Configurar Kits"])
        CU03(["CU-03: Ejecutar Checkout Civil"])
        CU03A(["CU-03a: Validar Alerta Roja Zonal"])
        CU03B(["CU-03b: Verificar y Reservar Stock TTL 15m"])
        CU03C(["CU-03c: Pantalla Cívica Informativa HTTP 423"])
        CU05(["CU-05: Descargar Ficha Resiliencia PDF"])
        CU04(["CU-04: Declarar Alerta Roja ERCC"])
        CU04A(["CU-04a: Bloquear Venta y Congelar Stock"])
        CU06(["CU-06: Despacho Masivo Protección Civil"])
        CU07(["CU-07: Actualizar Inventario y Proveedores"])
    end

    Ciudadano --> CU01
    Ciudadano --> CU02
    Ciudadano --> CU03
    Ciudadano --> CU05

    ERCC --> CU04
    Operador --> CU06
    Operador --> CU07
    CU03 --> Pasarela

    CU03 -.->|"<<include>>"| CU03A
    CU03 -.->|"<<include>>"| CU03B
    CU04 -.->|"<<include>>"| CU04A

    CU02 -.->|"<<extend>>"| CU01
    CU03C -.->|"<<extend>> Alerta Roja = TRUE"| CU03
    CU05 -.->|"<<extend>> Pedido confirmado"| CU03
    CU06 -.->|"<<extend>> Reasignación de stock"| CU04
```
