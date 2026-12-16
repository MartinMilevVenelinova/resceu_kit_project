# Casos de uso · rescEU-Kit

Los actores se sitúan fuera del sistema. Los óvalos representan las acciones del ciudadano y del gestor. El pago es una simulación local.

```mermaid
flowchart LR
    C[Ciudadano]
    G[Gestor de Protección Civil]
    subgraph S["rescEU-Kit"]
        Cal(["Calcular provisiones"])
        Cat(["Comparar kits"])
        Car(["Preparar carrito"])
        Acceso(["Registrarse o iniciar sesión"])
        Sesion(["Verificar sesión del comprador"])
        Com(["Confirmar pedido"])
        Stock(["Validar stock y alertas"])
        Bono(["Validar bono"])
        Pdf(["Descargar ficha PDF"])
        Inv(["Consultar inventario"])
        Alerta(["Activar o liberar alerta de kit o zona"])
        Salida(["Registrar envío prioritario"])
        Reserva(["Comprobar reserva"])
        Emitir(["Emitir bono de prueba"])
    end
    C --- Cal
    C --- Cat
    C --- Car
    C --- Acceso
    C --- Com
    Com -.->|«include»| Sesion
    Pdf -.->|«include» en nuevos pedidos| Sesion
    C --- Pdf
    Com -.->|«include»| Stock
    Bono -.->|«extend» si se solicita descuento| Com
    Pdf -.->|«extend» tras confirmación| Com
    G --- Inv
    G --- Alerta
    G --- Salida
    G --- Emitir
    Salida -.->|«include»| Reserva
```

La confirmación incluye la comprobación de existencias y alertas. La descarga comienza al confirmar y también puede iniciarse desde el recibo. La salida prioritaria requiere un kit reservado. La alerta de zona bloquea los pedidos civiles al código postal elegido. [Matriz de requisitos](../ers_fase2.md).

## Anexo histórico del Día 3

El siguiente modelo conserva el diseño conceptual de la fase inicial. La versión evaluable está representada arriba. La reserva temporal con TTL, los proveedores, los ámbitos territoriales adicionales y la pasarela externa son alternativas de aquel diseño.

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
