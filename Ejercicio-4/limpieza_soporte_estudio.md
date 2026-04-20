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
Porque Pandas opera sobre columnas completas (vectorizado), no fila por fila. `try/except` funciona para valores individuales, no para operaciones vectorizadas.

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

---

### ¿Por qué usar `execute_values` en lugar de un loop con `execute`?

```python
# ❌ Lento — hace un INSERT por cada fila
for fila in datos:
    cursor.execute("INSERT INTO tabla VALUES (%s, %s)", fila)

# ✅ Rápido — inserta todo en una sola operación
execute_values(cursor, "INSERT INTO tabla VALUES %s", datos)
```

`execute_values` envía todos los registros en una sola query. Con 100.000 filas la diferencia es de minutos vs segundos.

---

### ¿Qué es el patrón de mapeo FK y por qué es necesario?

Cuando insertas en `fact_ventas` necesitas los IDs que PostgreSQL generó para cada dimensión, no los valores originales. El patrón es:

```python
# 1. Insertas la dimensión
execute_values(cursor, "INSERT INTO dim_producto (sku) VALUES %s ...", datos)
conn.commit()

# 2. Recuperas los IDs que PostgreSQL asignó
cursor.execute("SELECT producto_id, sku FROM dim_producto")
map_producto = {sku: pid for pid, sku in cursor.fetchall()}

# 3. Usas el mapa para construir fact_ventas
producto_id = map_producto.get(r["SKU"])
```

**¿Por qué un diccionario y no un SELECT por cada fila?**
Buscar en un diccionario es O(1) — instantáneo sin importar el tamaño. Hacer un `SELECT` por cada una de las 105.900 filas sería extremadamente lento.

---

### ¿Qué es `ON CONFLICT DO NOTHING`?

Es una cláusula de PostgreSQL que le dice: "si este registro ya existe (viola una restricción UNIQUE o PRIMARY KEY), ignóralo sin lanzar error". Es esencial para que el pipeline sea **idempotente** — puedes correrlo varias veces sin duplicar datos.

```sql
INSERT INTO dim_producto (sku, nombre)
VALUES ('JNE3797', 'Producto X')
ON CONFLICT (sku) DO NOTHING;
```

---

### ¿Por qué `iterrows()` en lugar de `itertuples()`?

```python
# iterrows() — acceso por nombre de columna exacto
for _, r in df.iterrows():
    valor = r["Order ID"]  # funciona con espacios y guiones

# itertuples() — convierte nombres a atributos Python
for r in df.itertuples():
    valor = r.Order_ID  # renombra columnas de forma impredecible
```

`iterrows()` es más lento que `itertuples()` pero más seguro cuando las columnas tienen nombres con espacios, guiones o caracteres especiales.

---

## Errores comunes y cómo resolverlos

| Error | Causa | Solución |
|---|---|---|
| `GeneratedAlways: cannot insert into column` | La columna es `GENERATED ALWAYS AS` en PostgreSQL | No incluirla en el INSERT, PostgreSQL la calcula sola |
| `FK not found: 0 registros en fact_ventas` | El mapeo no cruza bien | Usar `iterrows()` en lugar de `itertuples()` |
| `DtypeWarning: mixed types` | Columna con tipos mezclados en el CSV | Agregar `low_memory=False` al `read_csv` |
| `ZeroDivisionError` | División entre cero en columna Qty | Usar `.where(df["Qty"] != 0, other=float("nan"))` |

---

## Preguntas frecuentes de examen

**¿Por qué las credenciales van en `.env` y no en el código?**
Porque el código se sube a GitHub y las credenciales hardcodeadas quedarían expuestas públicamente. El `.env` se agrega al `.gitignore` para que nunca se suba al repositorio.

**¿Qué es idempotencia en un pipeline?**
Un pipeline es idempotente cuando puedes ejecutarlo múltiples veces con el mismo resultado — sin duplicar datos ni lanzar errores. Se logra con `ON CONFLICT DO NOTHING` en los INSERT.

**¿Por qué cargar primero las dimensiones y luego fact_ventas?**
Porque `fact_ventas` tiene llaves foráneas que referencian las dimensiones. Si intentas insertar en `fact_ventas` antes de que existan los registros en las dimensiones, PostgreSQL lanzará un error de violación de FK.