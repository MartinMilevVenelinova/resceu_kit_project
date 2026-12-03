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
