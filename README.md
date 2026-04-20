# README - Desempeï¿½o Test RetailCo
## EDA Reporte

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
## EDA Soporte de Estudio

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
Porque un código postal no es una magnitud — no tiene sentido sumar dos códigos postales ni calcular su promedio. Además, al convertirlo a `float`, Pandas agrega `.0` al final (`400081.0`), corrompiendo el valor original del código. Tratarlo como número introduce decimales y permite operaciones sin sentido como promediar códigos postales.
## Limpieza Reporte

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
## Limpieza Soporte de Estudio

# Soporte de estudio — Ejercicio 4: Limpieza, Transformación y Carga

## Conceptos clave

### ¿Qué es `drop_duplicates()` y cuándo usarlo?
Elimina filas repetidas basándose en las columnas que le indiques. El parámetro `subset` define el criterio — si no lo especificas, compara todas las columnas.

```python
df.drop_duplicates(subset=["Order ID"])  # conserva la primera aparición
df.duplicated(subset=["Order ID"]).sum() # solo cuenta, no elimina
```

**Regla para recordar:** Siempre imprime cuántos duplicados eliminaste y con qué criterio. En un examen te van a preguntar por qué elegiste esa columna.

---

### ¿Cuándo eliminar nulos y cuándo reemplazarlos?

| Situación | Decisión |
|---|---|
| El nulo está en una columna crítica para el análisis (Amount, Qty) | Eliminar la fila |
| El nulo representa "ausencia de algo" (promotion-ids, fulfilled-by) | Reemplazar con valor centinela |
| El nulo afecta muy pocas filas (< 1%) | Reemplazar para no perder datos |
| La columna tiene > 50% de nulos | Evaluar si vale la pena conservarla |

```python
df.dropna(subset=["Amount"])        # elimina filas con nulo en Amount
df["col"].fillna("Unknown")         # reemplaza nulos con "Unknown"
df = df.drop(columns=["Unnamed: 22"]) # elimina columna completa
```

---

### ¿Cómo convertir fechas correctamente?

```python
pd.to_datetime(df["Date"], format="%m-%d-%y")
```

**Formatos más comunes:**
| Formato | Ejemplo |
|---|---|
| `%m-%d-%y` | 04-30-22 |
| `%Y-%m-%d` | 2022-04-30 |
| `%d/%m/%Y` | 30/04/2022 |

Una vez convertida a `datetime`, puedes extraer partes con el accessor `dt`:

```python
df["Date"].dt.month          # mes
df["Date"].dt.quarter        # trimestre
df["Date"].dt.year           # año
df["Date"].dt.day            # día
df["Date"].dt.isocalendar().week  # semana del año (ISO)
```

---

### ¿Cómo manejar la división por cero?

```python
# where reemplaza los ceros en Qty con NaN antes de dividir
df["ticket_promedio"] = (
    df["Amount"] / df["Qty"].where(df["Qty"] != 0, other=float("nan"))
).fillna(0.0).round(2)
```

**¿Por qué no usar `try/except` aquí?**
Porque Pandas opera sobre columnas completas (vectorizado), no fila por fila. `try/except` funciona para valores individuales, no para operaciones aritméticas vectorizadas.

---

### ¿Cómo conectar a PostgreSQL con psycopg2?

```python
import psycopg2
from psycopg2.extras import execute_values
from dotenv import load_dotenv
import os

load_dotenv("../.env")  # carga las variables del archivo .env

conn = psycopg2.connect(
    host=os.getenv("DB_HOST"),
    port=os.getenv("DB_PORT"),
    dbname=os.getenv("DB_NAME"),
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD")
)
cursor = conn.cursor()
```

**Flujo obligatorio:**
1. `conn = psycopg2.connect(...)` — abre la conexión
2. `cursor = conn.cursor()` — crea el cursor para ejecutar queries
3. `cursor.execute(query)` o `execute_values(cursor, query, datos)` — ejecuta
4. `conn.commit()` — confirma los cambios (sin esto no se guardan)
5. `cursor.close()` / `conn.close()` — cierra la conexión
## GrÃ¡ficos DocumentaciÃ³n

# DocumentaciÃ³n de grÃ¡ficos â€” Dashboard de AnÃ¡lisis

## VisualizaciÃ³n 1 â€” Top 10 SKU por revenue total
**Tipo de grÃ¡fico:** Barras horizontales

**JustificaciÃ³n:** Se eligieron barras horizontales porque estamos comparando categorÃ­as discretas (SKUs) entre sÃ­. La orientaciÃ³n horizontal facilita la lectura de los nombres de los SKUs, que son cadenas largas que quedarÃ­an rotadas o cortadas. El eje X representa magnitud (revenue), lo que permite comparar visualmente de forma inmediata cuÃ¡l SKU lidera.

---

## VisualizaciÃ³n 2 â€” EvoluciÃ³n mensual de ventas
**Tipo de grÃ¡fico:** LÃ­neas con anotaciÃ³n del mes pico

**JustificaciÃ³n:** Se eligiÃ³ un grÃ¡fico de lÃ­neas porque estamos representando una tendencia en el tiempo â€” una variable continua que evoluciona mes a mes. Las lÃ­neas conectan los puntos y comunican la direcciÃ³n del cambio (sube, baja, se estabiliza), algo que las barras no transmiten con la misma claridad. La anotaciÃ³n del mes pico (abril 2022) guÃ­a al lector hacia el hallazgo mÃ¡s importante sin que tenga que buscarlo.

---

## VisualizaciÃ³n 3 â€” Ticket promedio por categorÃ­a
**Tipo de grÃ¡fico:** Barras verticales

**JustificaciÃ³n:** Se eligieron barras verticales porque comparamos una mÃ©trica numÃ©rica (ticket promedio) entre un nÃºmero reducido de categorÃ­as discretas. La orientaciÃ³n vertical es la convenciÃ³n estÃ¡ndar para comparaciones de este tipo cuando los nombres de las categorÃ­as son cortos y caben en el eje X sin rotaciÃ³n. Ordenar las barras de mayor a menor permite identificar rÃ¡pidamente quÃ© categorÃ­a tiene el precio unitario mÃ¡s alto.

---

## VisualizaciÃ³n 4 â€” Revenue por canal de venta
**Tipo de grÃ¡fico:** Donut (anillo)

**JustificaciÃ³n:** Se eligiÃ³ un grÃ¡fico de donut porque solo hay dos canales (Expedited y Standard), lo que hace que la comparaciÃ³n de proporciones sea el insight mÃ¡s relevante â€” no la magnitud absoluta sino quÃ© porcentaje del revenue total representa cada canal. Con dos categorÃ­as el donut es limpio y legible, y comunica de forma inmediata la distribuciÃ³n. Si los canales fueran mÃ¡s de cuatro, se optarÃ­a por barras para evitar que el grÃ¡fico circular sea difÃ­cil de leer.
## EDA Soporte de Estudio
# Soporte de estudio â€” Ejercicio 3 EDA

## Â¿QuÃ© es un EDA y por quÃ© se hace primero?

EDA significa *Exploratory Data Analysis* (AnÃ¡lisis Exploratorio de Datos). Es el primer paso antes de limpiar, transformar o modelar cualquier dato. Su objetivo es entender la estructura del dataset, detectar problemas y formular hipÃ³tesis. Sin un EDA bien hecho, cualquier anÃ¡lisis posterior puede estar construido sobre datos corruptos.

---

## Bloque 1 â€” DiagnÃ³stico inicial

```python
df.shape          # (filas, columnas) â€” te dice el tamaÃ±o del dataset
df.dtypes         # tipo de dato que Pandas asignÃ³ a cada columna
df.isnull().sum() # conteo de nulos por columna
```

**Conceptos clave:**
- Pandas asigna tipos automÃ¡ticamente al leer un CSV. No siempre lo hace bien.
- `object` en Pandas equivale a `str` â€” cualquier columna con texto mezcla quedarÃ¡ como `object`.
- Los nulos en Pandas se representan como `NaN` (*Not a Number*). `isnull()` devuelve `True` donde hay un `NaN`.

**Â¿Por quÃ© dividir entre `len(df)` y multiplicar por 100?**
Porque `isnull().sum()` te da un conteo absoluto. Dividir entre el total de filas y multiplicar por 100 lo convierte en porcentaje, que es mÃ¡s fÃ¡cil de interpretar â€” decir "69.55% nulos" es mÃ¡s claro que "89.698 nulos".
