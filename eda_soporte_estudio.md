# Soporte de estudio — Ejercicio 3 EDA

## ¿Qué es un EDA y por qué se hace primero?

EDA significa *Exploratory Data Analysis* (Análisis Exploratorio de Datos). Es el primer paso antes de limpiar, transformar o modelar cualquier dato. Su objetivo es entender la estructura del dataset, detectar problemas y formular hipótesis. Sin un EDA bien hecho, cualquier análisis posterior puede estar construido sobre datos corruptos.

---

## Bloque 1 — Diagnóstico inicial

```python
df.shape          # (filas, columnas) — te dice el tamaño del dataset
df.dtypes         # tipo de dato que Pandas asignó a cada columna
df.isnull().sum() # conteo de nulos por columna
```

**Conceptos clave:**
- Pandas asigna tipos automáticamente al leer un CSV. No siempre lo hace bien.
- `object` en Pandas equivale a `str` — cualquier columna con texto mezcla quedará como `object`.
- Los nulos en Pandas se representan como `NaN` (*Not a Number*). `isnull()` devuelve `True` donde hay un `NaN`.

**¿Por qué dividir entre `len(df)` y multiplicar por 100?**
Porque `isnull().sum()` te da un conteo absoluto. Dividir entre el total de filas y multiplicar por 100 lo convierte en porcentaje, que es más fácil de interpretar — decir "69.55% nulos" es más claro que "89.698 nulos".

---

## Bloque 2 — Identificación programática de problemas

```python
df['Date'].dtype          # verifica el tipo de una columna específica
df['Date'].iloc[0]        # accede al primer valor por posición
df['col'].isnull().mean() # porcentaje de nulos de una sola columna (entre 0 y 1)
df['col'].value_counts()  # frecuencia de cada valor único
```

**Conceptos clave:**
- `iloc` accede a filas por **posición numérica** (0, 1, 2...). Diferente a `loc` que accede por **etiqueta**.
- `value_counts()` es útil para detectar valores inesperados en columnas categóricas — si aparece `"False"` en una columna que debería tener nombres, algo salió mal.
- Filtrar con dos condiciones simultáneas: `df[condicion_a & condicion_b]` — el `&` es el AND lógico en Pandas, no `and`.

**¿Por qué confirmar los problemas en código y no solo a ojo?**
Porque el análisis debe ser **reproducible**. Cualquier persona que corra el script debe ver los mismos resultados. Documentar los problemas en código es la diferencia entre análisis y suposición.

---

## Bloque 3 — Estadísticas descriptivas

```python
df[columnas].describe()  # count, mean, std, min, 25%, 50%, 75%, max
df[df['Amount'] <= 0]    # filtra filas donde Amount es cero o negativo
```

**Conceptos clave:**
- `describe()` solo opera sobre columnas numéricas por defecto. Si le pasas una columna de texto, muestra conteo de únicos en lugar de estadísticas.
- **Desviación estándar (`std`):** qué tan dispersos están los datos alrededor de la media. Una `std` muy alta relativa a la media indica outliers.
- **Percentiles (25%, 50%, 75%):** dividen los datos en cuartos. El 50% es la mediana — más robusta que la media cuando hay outliers.
- **Valores imposibles:** son valores técnicamente válidos para el tipo de dato (no son nulos ni errores de tipo) pero que no tienen sentido de negocio. `Qty = 0` es un entero válido, pero una orden sin cantidad no existe en la realidad.

---

## Resumen de problemas encontrados en RetailCo

| # | Columna | Problema | Tipo de problema |
|---|---|---|---|
| 1 | `Date` | Tipo `str` en lugar de `datetime` | Tipo incorrecto |
| 2 | `ship-postal-code` | Tipo `float64` en lugar de `str` | Tipo incorrecto |
| 3 | `fulfilled-by` | 69.55% nulos | Nulos excesivos |
| 4 | `Amount` / `currency` | 6.04% nulos simultáneos | Nulos |
| 5 | `Unnamed: 22` | Columna sin valor analítico | Columna basura |
| 6 | `Amount` / `Qty` | 2.343 y 12.807 registros en cero | Valores imposibles |

---

## Pregunta frecuente de examen

**¿Por qué es crítico que `Date` sea `str` y no `datetime`?**
Porque Python no puede hacer operaciones temporales sobre strings. `"04-30-22" + 1 mes` no existe, pero `datetime(2022, 4, 30) + relativedelta(months=1)` sí. Sin convertir `Date`, es imposible extraer `mes`, `trimestre` o `semana_del_año`, lo que bloquea completamente el análisis temporal y la construcción de `dim_tiempo`.

**¿Por qué `ship-postal-code` no debe ser `float`?**
Porque un código postal no es una magnitud — no tiene sentido sumar dos códigos postales ni calcular su promedio. Además, al convertirlo a `float`, Pandas agrega `.0` al final (`400081.0`), corrompiendo el valor original del código.