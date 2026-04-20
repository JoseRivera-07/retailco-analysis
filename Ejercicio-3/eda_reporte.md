# EDA Reporte — RetailCo
## Problemas de calidad de datos identificados

### Problema 1 — `Date` con tipo de dato incorrecto
- **Qué es:** La columna `Date` fue interpretada por Pandas como `str` en lugar de `datetime`.
- **Columna afectada:** `Date`
- **Impacto potencial:** Impide realizar cualquier operación temporal como agrupar por mes, calcular tendencias o generar las columnas derivadas `mes`, `trimestre` y `semana_del_año` requeridas en el ejercicio 4.

---

### Problema 2 — `ship-postal-code` con tipo de dato incorrecto
- **Qué es:** La columna fue interpretada como `float64` en lugar de `str`. Pandas la leyó como número porque todos los valores son dígitos.
- **Columna afectada:** `ship-postal-code`
- **Impacto potencial:** Los códigos postales no son magnitudes numéricas — no tiene sentido calcular su promedio (463.966) ni usarlos en operaciones aritméticas. Además, la conversión a `float` introduce decimales (`400081.0`) que corrompen el valor original.

---

### Problema 3 — `fulfilled-by` casi vacía
- **Qué es:** El 69.55% de los registros no tienen valor en esta columna (89.698 filas nulas).
- **Columna afectada:** `fulfilled-by`
- **Impacto potencial:** La columna no es confiable para análisis de canal de despacho. Se recomienda eliminarla del modelo analítico o imputarla con un valor centinela como `"Unknown"` si se requiere conservar.

---

### Problema 4 — Filas sin `Amount` ni `currency`
- **Qué es:** 7.795 filas tienen simultáneamente `Amount` y `currency` nulos, lo que indica órdenes sin información económica.
- **Columnas afectadas:** `Amount`, `currency`
- **Impacto potencial:** Estas filas inflan el conteo de órdenes sin aportar al cálculo de revenue. Deben eliminarse antes de cualquier análisis financiero.

---

### Problema 5 — `Unnamed: 22` sin valor analítico
- **Qué es:** Columna generada por un error de exportación del CSV original. Contiene valores `False` en 79.925 filas y nulos en 49.050.
- **Columna afectada:** `Unnamed: 22`
- **Impacto potencial:** No representa ninguna variable de negocio. Debe eliminarse en la etapa de limpieza.

---

### Problema 6 — Valores imposibles en `Amount` y `Qty`
- **Qué es:** 2.343 registros tienen `Amount` igual a cero y 12.807 registros tienen `Qty` igual a cero.
- **Columnas afectadas:** `Amount`, `Qty`
- **Impacto potencial:** Una venta con monto o cantidad cero no tiene sentido de negocio. Distorsionan métricas como el ticket promedio y el revenue total.

---

## ¿Qué columnas tienen el tipo de dato incorrecto y por qué es crítico?

| Columna | Tipo actual | Tipo correcto | Por qué es crítico |
|---|---|---|---|
| `Date` | `str` | `datetime` | Sin conversión no es posible extraer `mes`, `trimestre` ni `semana_del_año`, bloqueando todo el análisis temporal |
| `ship-postal-code` | `float64` | `str` | Tratarlo como número introduce decimales y permite operaciones sin sentido como promediar códigos postales |