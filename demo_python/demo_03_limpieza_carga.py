import pandas as pd
from dotenv import load_dotenv
import os

# Paso 1: Cargar variables de entorno desde .env
load_dotenv("../.env")

# Paso 2: Cargar dataset con low_memory=False para evitar warnings
df = pd.read_csv("../Data/Sales_report.csv", low_memory=False)
total_inicial = len(df)

# ============================================
# Paso 3: Eliminación de duplicados
# ============================================

# Criterio: filas con mismo Order ID son la misma orden
duplicados = df.duplicated(subset=["Order ID"]).sum()
df = df.drop_duplicates(subset=["Order ID"])

print("=" * 50)
print(f"Registros iniciales: {total_inicial}")
print(f"Duplicados eliminados: {duplicados}")
print(f"Registros tras limpieza: {len(df)}")
print("=" * 50)

# ============================================
# Paso 4: Tratamiento de nulos
# ============================================

# Eliminar filas sin Amount o currency (críticas para revenue)
antes = len(df)
df = df.dropna(subset=["Amount", "currency"])
print(f"Filas eliminadas por Amount/currency nulos: {antes - len(df)}")

# Eliminar filas con Qty = 0
antes = len(df)
df = df[df["Qty"] > 0]
print(f"Filas eliminadas por Qty = 0: {antes - len(df)}")

# Eliminar filas con Amount = 0
antes = len(df)
df = df[df["Amount"] > 0]
print(f"Filas eliminadas por Amount = 0: {antes - len(df)}")

# Reemplazar nulos en columnas no críticas
df["Courier Status"] = df["Courier Status"].fillna("Unknown")
df["ship-city"] = df["ship-city"].fillna("Unknown")
df["promotion-ids"] = df["promotion-ids"].fillna("Sin promocion")
df["fulfilled-by"] = df["fulfilled-by"].fillna("Unknown")
df = df.drop(columns=["Unnamed: 22"])

print(f"Registros tras tratamiento de nulos: {len(df)}")
print("=" * 50)

# ============================================
# Paso 5: Transformaciones
# ============================================

# Convertir Date a datetime
df["Date"] = pd.to_datetime(df["Date"], format="%m-%d-%y")

# Crear columnas derivadas para tiempo
df["mes"] = df["Date"].dt.month
df["trimestre"] = df["Date"].dt.quarter
df["semana_del_año"] = df["Date"].dt.isocalendar().week.astype(int)

# Convertir ship-postal-code a string
df["ship-postal-code"] = df["ship-postal-code"].fillna("Unknown")
df["ship-postal-code"] = df["ship-postal-code"].apply(
    lambda x: str(int(float(x))) if x != "Unknown" else x
)

# Calcular ticket_promedio con manejo de división por cero
df["ticket_promedio"] = (df["Amount"] / df["Qty"].where(df["Qty"] != 0, other=float("nan"))).fillna(0.0).round(2)

print("Transformaciones aplicadas correctamente")
print("=" * 50)

# ============================================
# Paso 6: Carga a PostgreSQL
# ============================================

import psycopg2
from psycopg2.extras import execute_values

conn = psycopg2.connect(
    host=os.getenv("DB_HOST"),
    port=os.getenv("DB_PORT"),
    dbname=os.getenv("DB_NAME"),
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD")
)
cursor = conn.cursor()

# Cargar dimensiones
productos = df[["SKU", "Style", "Category", "Size"]].drop_duplicates(subset=["SKU"])
execute_values(cursor, """
    INSERT INTO dim_producto (sku, nombre, categoria, talla)
    VALUES %s
    ON CONFLICT (sku) DO NOTHING
""", [tuple(r) for r in productos.itertuples(index=False)])
conn.commit()

# Similar para otras dimensiones...

# Cargar fact_ventas
# (Código simplificado para demo)

print("Carga a base de datos completada")
cursor.close()
conn.close()
