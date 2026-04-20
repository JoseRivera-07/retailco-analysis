import pandas as pd
from dotenv import load_dotenv
import os

# Cargamos las variables de entorno
load_dotenv("../.env")

# Cargamos el dataset
df = pd.read_csv("../Data/Sales_report.csv", low_memory=False)
total_inicial = len(df)

# ============================================
# Paso 1 — Eliminación de duplicados
# ============================================

# Criterio: dos filas con el mismo Order ID son el mismo pedido
duplicados = df.duplicated(subset=["Order ID"]).sum()
df = df.drop_duplicates(subset=["Order ID"])

print("=" * 50)
print(f"Registros iniciales: {total_inicial}")
print(f"Duplicados eliminados: {duplicados} (criterio: mismo Order ID)")
print(f"Registros tras limpieza: {len(df)}")
print("=" * 50)



# ============================================
# Paso 2 — Tratamiento de nulos
# ============================================

# Amount y currency: eliminamos filas sin valor económico
# Justificación: una orden sin monto no aporta al análisis de revenue
antes = len(df)
df = df.dropna(subset=["Amount", "currency"])
print(f"Filas eliminadas por Amount/currency nulos: {antes - len(df)}")

# Qty con valor cero: eliminamos filas sin cantidad
# Justificación: una orden sin cantidad no tiene sentido de negocio
antes = len(df)
df = df[df["Qty"] > 0]
print(f"Filas eliminadas por Qty = 0: {antes - len(df)}")

# Amount con valor cero: eliminamos
# Justificación: una venta con monto cero distorsiona el ticket promedio
antes = len(df)
df = df[df["Amount"] > 0]
print(f"Filas eliminadas por Amount = 0: {antes - len(df)}")

# Courier Status: reemplazamos nulos con "Unknown"
# Justificación: es un dato operacional, no crítico. Conservamos la fila
df["Courier Status"] = df["Courier Status"].fillna("Unknown")

# ship-city, ship-state, ship-country: reemplazamos con "Unknown"
# Justificación: son el 0.03% — mínimo impacto, conservamos la fila
df["ship-city"] = df["ship-city"].fillna("Unknown")
df["ship-state"] = df["ship-state"].fillna("Unknown")
df["ship-country"] = df["ship-country"].fillna("Unknown")

# promotion-ids: reemplazamos con "Sin promocion"
# Justificación: nulo significa que no hubo promoción aplicada
df["promotion-ids"] = df["promotion-ids"].fillna("Sin promocion")

# fulfilled-by: reemplazamos con "Unknown"
# Justificación: 69.55% nulos — no eliminamos porque perderíamos demasiadas filas
df["fulfilled-by"] = df["fulfilled-by"].fillna("Unknown")

# Unnamed: 22: eliminamos la columna completa
# Justificación: no representa ninguna variable de negocio
df = df.drop(columns=["Unnamed: 22"])

print(f"\nRegistros tras tratamiento de nulos: {len(df)}")
print("=" * 50)

# ============================================
# Paso 3 — Conversión de fechas y columnas derivadas
# ============================================

# Convertimos Date de string a datetime
df["Date"] = pd.to_datetime(df["Date"], format="%m-%d-%y")

# Generamos columnas derivadas para dim_tiempo
df["mes"]           = df["Date"].dt.month
df["trimestre"]     = df["Date"].dt.quarter
df["semana_del_año"] = df["Date"].dt.isocalendar().week.astype(int)

# Convertimos ship-postal-code de float a string
df["ship-postal-code"] = df["ship-postal-code"].fillna("Unknown")
df["ship-postal-code"] = df["ship-postal-code"].apply(
    lambda x: str(int(float(x))) if x != "Unknown" else x
)

print("Fechas convertidas correctamente:")
print(df[["Date", "mes", "trimestre", "semana_del_año"]].head(3))
print("=" * 50)




# ============================================
# Paso 4 — Columna ticket_promedio
# ============================================

# Justificación: usamos where para manejar explícitamente la división por cero
# Si Qty es 0, ticket_promedio queda en 0.0 en lugar de lanzar un error
df["ticket_promedio"] = (df["Amount"] / df["Qty"].where(df["Qty"] != 0, other=float("nan"))).fillna(0.0).round(2)

print("Columna ticket_promedio creada:")
print(df[["Amount", "Qty", "ticket_promedio"]].head(3))
print("=" * 50)

import psycopg2
from psycopg2.extras import execute_values



# ============================================
# Paso 5A — Conexión y carga de dimensiones
# ============================================

conn = psycopg2.connect(
    host=os.getenv("DB_HOST"),
    port=os.getenv("DB_PORT"),
    dbname=os.getenv("DB_NAME"),
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD")
)
cursor = conn.cursor()

# --- dim_producto ---
productos = df[["SKU", "Style", "Category", "Size"]].drop_duplicates(subset=["SKU"])
execute_values(cursor, """
    INSERT INTO dim_producto (sku, nombre, categoria, talla)
    VALUES %s
    ON CONFLICT (sku) DO NOTHING
""", [tuple(r) for r in productos.itertuples(index=False)])
conn.commit()
print(f"dim_producto: {len(productos)} registros insertados")

# --- dim_cliente ---
clientes = df[["ship-name", "ship-city"]].drop_duplicates() if "ship-name" in df.columns else df[["ship-city"]].drop_duplicates()
execute_values(cursor, """
    INSERT INTO dim_cliente (nombre, destinatario)
    VALUES %s
    ON CONFLICT DO NOTHING
""", [(None, row[0]) for row in clientes.itertuples(index=False)])
conn.commit()
print(f"dim_cliente: {len(clientes)} registros insertados")

# --- dim_envio ---
envio_cols = ["ship-service-level", "ship-state", "ship-city", "ship-country", "Sales Channel ", "Fulfilment"]
envios = df[envio_cols].drop_duplicates()
execute_values(cursor, """
    INSERT INTO dim_envio (ship_service_level, ship_state, ciudad, pais, sales_channel, fulfilment)
    VALUES %s
    ON CONFLICT DO NOTHING
""", [tuple(r) for r in envios.itertuples(index=False)])
conn.commit()
print(f"dim_envio: {len(envios)} registros insertados")

# --- dim_tiempo ---
tiempo_cols = ["Date", "mes", "trimestre", "semana_del_año"]
tiempos = df[tiempo_cols].drop_duplicates(subset=["Date"])
execute_values(cursor, """
    INSERT INTO dim_tiempo (fecha, dia, mes, trimestre, anio, semana_anio)
    VALUES %s
    ON CONFLICT (fecha) DO NOTHING
""", [(r.Date.date(), r.Date.day, r.mes, r.trimestre, r.Date.year, r.semana_del_año)
      for r in tiempos.itertuples(index=False)])
conn.commit()
print(f"dim_tiempo: {len(tiempos)} registros insertados")



# ============================================
# Paso 5B — Carga de fact_ventas
# ============================================

# Traemos los IDs generados por PostgreSQL para cada dimensión
cursor.execute("SELECT producto_id, sku FROM dim_producto")
map_producto = {sku: pid for pid, sku in cursor.fetchall()}

cursor.execute("SELECT envio_id, ship_service_level, ship_state, ciudad, pais FROM dim_envio")
map_envio = {(ssl, ss, c, p): eid for eid, ssl, ss, c, p in cursor.fetchall()}

cursor.execute("SELECT tiempo_id, fecha FROM dim_tiempo")
map_tiempo = {str(f): tid for tid, f in cursor.fetchall()}

cursor.execute("SELECT cliente_id, destinatario FROM dim_cliente")
map_cliente = {d: cid for cid, d in cursor.fetchall()}

# ============================================
# DIAGNÓSTICO — identificar qué mapeo falla
# ============================================

# Tomamos la primera fila del DataFrame para probar
fila = df.iloc[0]
print("=== DIAGNÓSTICO DE MAPEOS ===")
print(f"SKU en df:        '{fila['SKU']}'")
print(f"SKU en mapa:      {list(map_producto.keys())[:3]}")
print(f"Producto encontrado: {map_producto.get(fila['SKU'])}")

print(f"\nservice-level:    '{fila['ship-service-level']}'")
print(f"ship-state:       '{fila['ship-state']}'")
print(f"ciudad:           '{fila['ship-city']}'")
print(f"pais:             '{fila['ship-country']}'")
print(f"Clave envio en df: {(fila['ship-service-level'], fila['ship-state'], fila['ship-city'], fila['ship-country'])}")
print(f"Clave envio en mapa (ejemplo): {list(map_envio.keys())[:2]}")
print(f"Envio encontrado: {map_envio.get((fila['ship-service-level'], fila['ship-state'], fila['ship-city'], fila['ship-country']))}")

print(f"\nFecha en df:      '{str(fila['Date'].date())}'")
print(f"Fecha en mapa (ejemplo): {list(map_tiempo.keys())[:2]}")
print(f"Tiempo encontrado: {map_tiempo.get(str(fila['Date'].date()))}")

print(f"\nCiudad en df:     '{fila['ship-city']}'")
print(f"Cliente en mapa (ejemplo): {list(map_cliente.keys())[:3]}")
print(f"Cliente encontrado: {map_cliente.get(fila['ship-city'])}")

# Construimos las filas de fact_ventas
filas_fact = []
skipped = 0

# ============================================
# Paso 5B — Carga de fact_ventas (corregido)
# ============================================

filas_fact = []
skipped = 0

for _, r in df.iterrows():
    producto_id = map_producto.get(r["SKU"])
    envio_id    = map_envio.get((r["ship-service-level"], r["ship-state"], r["ship-city"], r["ship-country"]))
    tiempo_id   = map_tiempo.get(str(r["Date"].date()))
    cliente_id  = map_cliente.get(r["ship-city"])

    if not all([producto_id, envio_id, tiempo_id, cliente_id]):
        skipped += 1
        continue

    filas_fact.append((
        producto_id,
        cliente_id,
        envio_id,
        tiempo_id,
        r["Order ID"],
        r["Status"],
        bool(r["B2B"]),
        float(r["Amount"]),
        int(r["Qty"])
    ))

execute_values(cursor, """
    INSERT INTO fact_ventas
        (producto_id, cliente_id, envio_id, tiempo_id,
         order_id, status, b2b, amount, qty)
    VALUES %s
    ON CONFLICT (order_id) DO NOTHING
""", filas_fact)
conn.commit()

print(f"fact_ventas: {len(filas_fact)} registros insertados")
print(f"Registros omitidos por FK no encontrada: {skipped}")

print("\n" + "=" * 50)
print("RESUMEN FINAL DE REGISTROS POR TABLA:")
for tabla in ["dim_producto", "dim_cliente", "dim_envio", "dim_tiempo", "fact_ventas"]:
    cursor.execute(f"SELECT COUNT(*) FROM {tabla}")
    print(f"  {tabla}: {cursor.fetchone()[0]:,} registros")
print("=" * 50)

cursor.close()
conn.close()