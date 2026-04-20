# Documentación del modelo dimensional — RetailCo

## ¿Por qué esquema estrella?

Se eligió sobre una **tabla plana** porque evita repetir datos de producto, cliente y envío en cada fila de venta, reduciendo redundancia y simplificando actualizaciones.

Se eligió sobre un **copo de nieve** porque, aunque este último normaliza más, obliga a escribir más `JOIN`s en cada consulta, haciéndolas más lentas y difíciles de mantener. El esquema estrella es el estándar para herramientas de BI como Power BI o Tableau, que lo optimizan de forma nativa.

| Criterio | Tabla plana | Copo de nieve | Estrella |
|---|---|---|---|
| Redundancia | Alta | Baja | Media |
| Velocidad de consulta | Rápida | Lenta | **Rápida** |
| Facilidad de uso | Media | Baja | **Alta** |

---

## ¿Qué diferencia hay entre OLTP y OLAP, y por qué RetailCo necesita ambas?

- **OLTP** — sistema operacional del día a día. Optimizado para escrituras rápidas y concurrentes (registrar ventas, actualizar inventario).
- **OLAP** — sistema analítico. Optimizado para leer y agregar grandes volúmenes de datos históricos (reportes, dashboards, tendencias).

RetailCo necesita ambas porque tienen propósitos que no se reemplazan entre sí. El flujo es:

```
OLTP (operaciones) → ETL → OLAP (análisis)
```

Sin OLTP se pierden transacciones en tiempo real. Sin OLAP no es posible tomar decisiones estratégicas sobre los datos históricos.

---

## ¿Qué columnas del dataset original quedaron fuera del modelo y por qué?

### Columnas incorporadas tras revisión de requerimientos

Después de revisar los requerimientos completos del proyecto, las siguientes columnas se incorporaron al modelo:

| Columna | Tabla destino | Justificación |
|---|---|---|
| `Order ID` | `fact_ventas.order_id` | Clave natural de la transacción. Necesaria para que el pipeline evite duplicados con `ON CONFLICT (order_id) DO NOTHING` |
| `Status` | `fact_ventas.status` | Permite identificar órdenes canceladas o pendientes en el dashboard ejecutivo |
| `B2B` | `fact_ventas.b2b` | Segmenta clientes empresariales de consumidores finales, requerido en el análisis de canal |
| `Sales Channel` | `dim_envio.sales_channel` | El análisis requiere calcular revenue por canal de venta |
| `Fulfilment` | `dim_envio.fulfilment` | Complementa el análisis de canal; describe quién despachó la orden |

### Columnas que fueron excluidas excluidas

| Columna | Motivo |
|---|---|
| `index` | Artefacto del CSV sin valor de negocio |
| `Style` | Se superpone con `categoria` y `sku` en `dim_producto`; no agrega información diferenciada |
| `ASIN` | Identificador interno de Amazon; no es relevante para el análisis de negocio de RetailCo |
| `Courier Status` | Dato operacional y volátil; pertenece al sistema OLTP, no al modelo analítico |
| `currency` | El dataset opera en una sola moneda; incluirla sería redundante. Si se incorporan múltiples monedas en el futuro, se modela como `dim_moneda` |
| `ship-postal-code` | Alta granularidad con datos sucios; ciudad y estado cubren la necesidad geográfica del análisis |
| `promotion-ids` | Estructura compleja (puede contener múltiples IDs por fila); requiere una tabla propia `dim_promocion` fuera del alcance de este modelo base |
| `Unnamed: 22` | Columna vacía o corrupta del CSV original |

> Las columnas excluidas son candidatas a incorporarse en una siguiente iteración del modelo si los requerimientos de negocio lo justifican.