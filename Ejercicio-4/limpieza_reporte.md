# Reporte de Limpieza y Carga — RetailCo

## Resumen del proceso

| Etapa | Registros |
|---|---|
| Dataset inicial | 128,975 |
| Tras eliminar duplicados | 120,378 |
| Tras tratar nulos y valores imposibles | 105,900 |
| **Registros cargados en fact_ventas** | **105,900** |

---

## 1. Eliminación de duplicados

**Criterio:** Se identificaron duplicados por la columna `Order ID`, bajo el supuesto de que cada orden tiene un identificador único en el sistema de origen.

**Resultado:** Se eliminaron **8,597 filas** duplicadas, conservando la primera aparición de cada `Order ID`.

---

## 2. Tratamiento de nulos y valores imposibles

| Columna | Decisión | Justificación |
|---|---|---|
| `Amount` / `currency` | Eliminar fila | Una orden sin monto no aporta al análisis de revenue |
| `Qty = 0` | Eliminar fila | Una orden sin cantidad no tiene sentido de negocio |
| `Amount = 0` | Eliminar fila | Distorsiona el cálculo del ticket promedio |
| `Courier Status` | Reemplazar con `"Unknown"` | Dato operacional no crítico; conservamos la fila |
| `ship-city/state/country` | Reemplazar con `"Unknown"` | Solo el 0.03% de filas afectadas |
| `promotion-ids` | Reemplazar con `"Sin promocion"` | Nulo significa ausencia de promoción, no dato faltante |
| `fulfilled-by` | Reemplazar con `"Unknown"` | 69.55% nulos — eliminar significaría perder demasiadas filas |
| `Unnamed: 22` | Eliminar columna | No representa ninguna variable de negocio |

---

## 3. Transformaciones aplicadas

- **`Date`** convertida de `str` a `datetime` con formato `%m-%d-%y`
- Columnas derivadas generadas: `mes`, `trimestre`, `semana_del_año`
- **`ship-postal-code`** convertida de `float64` a `str` eliminando el decimal
- **`ticket_promedio`** calculada como `Amount / Qty` con manejo de división por cero

---

## 4. Carga a PostgreSQL

**Estrategia de carga:**
1. Se extrajeron los valores únicos de cada dimensión desde el DataFrame limpio
2. Se insertaron en cada tabla dimensional usando `ON CONFLICT DO NOTHING`
3. Se recuperaron los IDs generados por PostgreSQL para construir los mapeos FK
4. Se construyó `fact_ventas` cruzando cada fila con sus IDs correspondientes

**Resultado final por tabla:**

| Tabla | Registros |
|---|---|
| `dim_producto` | 6,986 |
| `dim_cliente` | 50,934 |
| `dim_envio` | 69,492 |
| `dim_tiempo` | 91 |
| `fact_ventas` | 105,900 |