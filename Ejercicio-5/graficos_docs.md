# Documentación de gráficos — Dashboard de Análisis

## Visualización 1 — Top 10 SKU por revenue total
**Tipo de gráfico:** Barras horizontales

**Justificación:** Se eligieron barras horizontales porque estamos comparando categorías discretas (SKUs) entre sí. La orientación horizontal facilita la lectura de los nombres de los SKUs, que son cadenas largas que en barras verticales quedarían rotadas o cortadas. El eje X representa magnitud (revenue), lo que permite comparar visualmente de forma inmediata cuál SKU lidera.

---

## Visualización 2 — Evolución mensual de ventas
**Tipo de gráfico:** Líneas con anotación del mes pico

**Justificación:** Se eligió un gráfico de líneas porque estamos representando una tendencia en el tiempo — una variable continua que evoluciona mes a mes. Las líneas conectan los puntos y comunican la dirección del cambio (sube, baja, se estabiliza), algo que las barras no transmiten con la misma claridad. La anotación del mes pico (abril 2022) guía al lector hacia el hallazgo más importante sin que tenga que buscarlo.

---

## Visualización 3 — Ticket promedio por categoría
**Tipo de gráfico:** Barras verticales

**Justificación:** Se eligieron barras verticales porque comparamos una métrica numérica (ticket promedio) entre un número reducido de categorías discretas. La orientación vertical es la convención estándar para comparaciones de este tipo cuando los nombres de las categorías son cortos y caben en el eje X sin rotación. Ordenar las barras de mayor a menor permite identificar rápidamente qué categoría tiene el precio unitario más alto.

---

## Visualización 4 — Revenue por canal de venta
**Tipo de gráfico:** Donut (anillo)

**Justificación:** Se eligió un gráfico de donut porque solo hay dos canales (Expedited y Standard), lo que hace que la comparación de proporciones sea el insight más relevante — no la magnitud absoluta sino qué porcentaje del revenue total representa cada canal. Con dos categorías el donut es limpio y legible, y comunica de forma inmediata la distribución. Si los canales fueran más de cuatro, se optaría por barras para evitar que el gráfico circular sea difícil de leer.