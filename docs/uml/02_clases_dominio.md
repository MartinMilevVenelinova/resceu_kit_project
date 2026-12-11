# Día 3 · Clases del dominio

El diagrama conecta el cálculo de provisiones de un hogar con los kits que puede adquirir y los pedidos que realiza. Cada caja representa una clase. El signo `-` identifica un atributo privado y `+` una operación pública.

```mermaid
classDiagram
    direction TB
    class Hogar {
        -int adultos
        -int menores
        -int mayores
        +total_personas() int
    }
    class Calculo72h {
        -int dias
        -float litros_agua
        -int kcal_totales
        +calcular(int personas, int dias) void
    }
    class KitEmergencia {
        -str id_kit
        -str nombre
        -CategoriaKit categoria
        -Decimal precio_eur
        -int dias_autonomia
        -float raciones_agua_litros
        +calcular_precio_total(int cantidad) Decimal
    }
    class CategoriaKit {
        <<enumeration>>
        FAMILIAR
        MEDICO_TRAUMA
        BLACKOUT
        GO_BAG
    }
    class ElementoKit {
        -str nombre_articulo
        -int cantidad
        -bool es_critico
    }
    class InventarioStock {
        -int stock_disponible
        -int stock_reservado_pc
        +tiene_stock(int cantidad) bool
        +descontar_stock(int cantidad) void
        +reservar_para_proteccion_civil(int cantidad) void
    }
    class AlertaRoja {
        -str id_alerta
        -bool activa
        +activar() void
        +desactivar() void
    }
    class Pedido {
        -str id_pedido
        -str estado
        -bytes direccion_envio_cifrada
        +calcular_total() Decimal
        +confirmar() void
    }
    class LineaPedido {
        -int cantidad
        -Decimal precio_unitario_eur
        +calcular_subtotal() Decimal
    }
    class FichaResilienciaPDF {
        -str nombre_archivo
        +generar() bytes
    }
    Hogar "1" -- "0..*" Calculo72h : solicita
    Hogar "1" -- "0..*" Pedido : realiza
    KitEmergencia --> CategoriaKit : clasificado por
    KitEmergencia "1" *-- "1..*" ElementoKit : contiene
    KitEmergencia "1" -- "1" InventarioStock : dispone de
    AlertaRoja "0..*" -- "1..*" InventarioStock : afecta a
    Pedido "1" *-- "1..*" LineaPedido : contiene
    LineaPedido "0..*" --> "1" KitEmergencia : identifica
    Pedido "1" -- "0..1" FichaResilienciaPDF : genera
```

**Cómo leer las relaciones.** Un pedido de tres unidades del mismo kit puede tener una sola línea con cantidad 3. La multiplicidad `1..*` cuenta las líneas del pedido. Cada línea apunta a un kit y conserva el precio unitario de la compra. El rombo junto a Pedido indica que sus líneas forman parte de ese pedido.

**Reglas de la ERS.** El cálculo usa 3 litros y 2.000 kcal por persona y día (RF-01). Cada kit pertenece a una de cuatro categorías (RF-02). InventarioStock concentra las existencias y las unidades reservadas para Protección Civil: una alerta activa afecta a los kits médicos seleccionados (RF-04). La confirmación del pedido y el descuento de stock deben completarse en la misma transacción (RF-03 y RNF-03). Un pedido pendiente tiene cero fichas y la confirmación da lugar a una ficha PDF (RF-05).

[Especificación de requisitos](../ers_fase2.md)

## Modelo de referencia del entregable del Día 3

```mermaid
classDiagram
    class CategoriaKit {
        <<enumeration>>
        FAMILIAR
        TRAUMA
        BLACKOUT
        GOBAG
    }

    class GrupoEdad {
        <<enumeration>>
        ADULTO
        NINO
        ANCIANO
    }

    class EstadoPedido {
        <<enumeration>>
        PENDIENTE
        PAGADO
        BLOQUEADO_ALERTA
        CANCELADO
    }

    class NivelAlerta {
        <<enumeration>>
        CODIGO_POSTAL
        NUTS3
        NACIONAL
    }

    class Hogar {
        -id: UUID
        -email: str
        -telefono: str
        -codigo_postal: str
        -region_nuts3: str
        -created_at: datetime
        +obtener_resumen_anonimizado() dict
    }

    class MiembroHogar {
        -id: UUID
        -grupo_edad: GrupoEdad
        -es_lactante: bool
        -cantidad_mascotas: int
        -condiciones_especiales: str
        +obtener_kcal_diarias() int
    }

    class Calculo72h {
        -id: UUID
        -litros_agua_72h: float
        -kcal_totales_72h: int
        -botiquines_sugeridos: int
        -fecha_calculo: datetime
        +calcular_agua(personas: int, mascotas: int, lactantes: int) float
        +calcular_calorias(adultos: int, ninos: int, ancianos: int) int
        +recomendar_kits() List~str~
    }

    class KitEmergencia {
        -sku: str
        -nombre: str
        -categoria: CategoriaKit
        -certificacion_ce: str
        -precio_eur: float
        -peso_kg: float
        -dias_autonomia: int
        -raciones_agua_litros: float
        +calcular_precio_total(con_iva: bool) float
        +obtener_ficha_tecnica() dict
    }

    class ElementoKit {
        -id_elemento: str
        -nombre_articulo: str
        -cantidad: int
        -es_critico: bool
        -caducidad_anos: int
    }

    class InventarioStock {
        -sku: str
        -stock_disponible: int
        -stock_reservado_pc: int
        -umbral_alerta: int
        -ttl_reserva_seg: int
        +tiene_stock(cantidad: int) bool
        +reservar_temporal(cantidad: int) bool
        +descontar_stock(cantidad: int) None
        +desviar_a_proteccion_civil() int
    }

    class Pedido {
        -id: UUID
        -estado: EstadoPedido
        -total_eur: float
        -peso_total_kg: float
        -fecha_creacion: datetime
        +calcular_total() float
        +confirmar_pago() None
        +marcar_bloqueado_alerta() None
    }

    class LineaPedido {
        -cantidad: int
        -precio_unitario_eur: float
        +calcular_subtotal() float
    }

    class AlertaRoja {
        -id: UUID
        -codigo_postal: str
        -nivel: NivelAlerta
        -severidad: str
        -activo: bool
        -triggered_by: str
        -fecha_activacion: datetime
        +activar() None
        +desactivar() None
        +aplica_a_zona(cp: str) bool
    }

    class FichaResilienciaPDF {
        -id_ficha: UUID
        -puntos_encuentro: List~str~
        -frecuencias_radio: List~str~
        -fecha_rotacion_semestral: date
        -ruta_archivo: str
        +generar_documento(hogar: Hogar, pedido: Pedido) bytes
    }

    Hogar "1" *-- "1..*" MiembroHogar : compone
    Hogar "1" --> "0..*" Calculo72h : solicita
    Hogar "1" --> "0..*" Pedido : realiza

    KitEmergencia "1" *-- "1..*" ElementoKit : contiene
    KitEmergencia "1" -- "1" InventarioStock : controla
    KitEmergencia --> CategoriaKit : clasifica
    MiembroHogar --> GrupoEdad : tipifica
    Pedido --> EstadoPedido : estado
    AlertaRoja --> NivelAlerta : alcance

    Pedido "1" *-- "1..*" LineaPedido : incluye
    LineaPedido "0..*" --> "1" KitEmergencia : referencia
    Pedido "1" --> "0..1" FichaResilienciaPDF : genera
    AlertaRoja "0..*" ..> "0..*" InventarioStock : congela
```
