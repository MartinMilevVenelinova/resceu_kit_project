# Clases de dominio · rescEU-Kit

Modelo lógico de las entidades y operaciones. En Python, `KitEmergencia` y `Categoria` forman el modelo del catálogo. Los servicios operan sobre filas SQLite y datos de entrada. Los importes se expresan en céntimos.

```mermaid
classDiagram
    class KitEmergencia {
        +str id
        +str nombre
        +Categoria categoria
        +str descripcion
        +int precio
        +int stock
    }
    class Categoria {
        <<enumeration>>
        FAMILIAR
        MEDICA
        BLACKOUT
        MOCHILA
    }
    class Hogar {
        +int adultos
        +int ninos
        +int mayores
        +int dias
        +int mascotas
        +int lactantes
        +bool perfiles
        +calcular() Provisiones
    }
    class Provisiones {
        +float agua
        +int kcal
        +int botiquines
    }
    class Inventario {
        +bool bloqueado
        +activar_alerta()
        +despachar()
    }
    class Despacho {
        +str solicitud
        +int cantidad
        +str codigo_postal
        +datetime fecha
    }
    class ZonaAlerta {
        +str codigo_postal
    }
    class Pedido {
        +str id
        +str solicitud
        +str huella
        +bytes direccion
        +int base
        +int descuento
        +int iva
        +int total
    }
    class LineaPedido {
        +int cantidad
        +int precio
    }
    class Bono {
        +str huella
        +bytes destino
        +int vence
    }
    class FichaPDF {
        +generar_ficha() bytes
    }
    class Usuario {
        +str nombre
        +bytes sal
        +bytes derivada
    }
    class Sesion {
        +str huella
        +int vence
    }
    Usuario "1" --> "0..*" Sesion : inicia
    Usuario "0..1" --> "0..*" Pedido : realiza
    Usuario "0..1" --> "0..*" Bono : recibe
    Hogar ..> Provisiones : calcula
    KitEmergencia --> Categoria : pertenece
    KitEmergencia "1" *-- "1" Inventario : disponibilidad
    Despacho "0..*" --> "1" KitEmergencia : descuenta
    Pedido "1" *-- "1..*" LineaPedido : incluye
    LineaPedido "0..*" --> "1" KitEmergencia : identifica
    Pedido ..> ZonaAlerta : comprueba
    Pedido ..> Bono : valida y consume
    FichaPDF ..> Pedido : lee al descargar
```

El bloqueo y las existencias comparten la fila del kit. Cada línea conserva su precio al confirmar. Los bonos usados se consumen en la transacción. La ficha se vuelve a generar al descargarla. El cálculo del hogar se realiza en la pestaña y es independiente del pedido.

## Anexo histórico del Día 3

El siguiente modelo conserva el diseño conceptual de la fase inicial. La versión evaluable está representada arriba. La reserva temporal con TTL, los proveedores, los ámbitos territoriales adicionales y la pasarela externa son alternativas de aquel diseño.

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
