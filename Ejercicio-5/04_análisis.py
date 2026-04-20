import pandas as pd
import psycopg2
from dotenv import load_dotenv
import os
import warnings
warnings.filterwarnings("ignore")


load_dotenv("../.env")

# Conexión a PostgreSQL
conn = psycopg2.connect(
    host=os.getenv("DB_HOST"),
    port=os.getenv("DB_PORT"),
    dbname=os.getenv("DB_NAME"),
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD")
)

print("Conexión exitosa a PostgreSQL")

# Verificamos que las tablas tienen datos
query_check = """
    SELECT 
        (SELECT COUNT(*) FROM fact_ventas)  AS fact_ventas,
        (SELECT COUNT(*) FROM dim_producto) AS dim_producto,
        (SELECT COUNT(*) FROM dim_tiempo)   AS dim_tiempo,
        (SELECT COUNT(*) FROM dim_envio)    AS dim_envio
"""
df_check = pd.read_sql(query_check, conn)
print("\nRegistros por tabla:")
print(df_check)
print("=" * 50)


# ============================================
# Análisis 1 — Top 10 SKU por revenue total
# ============================================

query_top10_sku = """
    SELECT 
        p.sku,
        p.categoria,
        SUM(f.amount) AS revenue_total
    FROM fact_ventas f
    JOIN dim_producto p ON f.producto_id = p.producto_id
    GROUP BY p.sku, p.categoria
    ORDER BY revenue_total DESC
    LIMIT 10
"""

df_top10 = pd.read_sql(query_top10_sku, conn)

print("TOP 10 SKU POR REVENUE TOTAL:")
print(df_top10.to_string(index=False))
print("=" * 50)

# ============================================
# Análisis 2 — Ventas totales por mes
# ============================================

query_ventas_mes = """
    SELECT
        t.anio,
        t.mes,
        SUM(f.amount)  AS revenue_total,
        COUNT(*)       AS total_ordenes
    FROM fact_ventas f
    JOIN dim_tiempo t ON f.tiempo_id = t.tiempo_id
    GROUP BY t.anio, t.mes
    ORDER BY t.anio, t.mes
"""

df_ventas_mes = pd.read_sql(query_ventas_mes, conn)

# Columna legible para el mes
df_ventas_mes["periodo"] = df_ventas_mes["anio"].astype(str) + "-" + df_ventas_mes["mes"].astype(str).str.zfill(2)

print("VENTAS TOTALES POR MES:")
print(df_ventas_mes[["periodo", "revenue_total", "total_ordenes"]].to_string(index=False))
print(f"\nMes pico: {df_ventas_mes.loc[df_ventas_mes['revenue_total'].idxmax(), 'periodo']}")
print("=" * 50)

# ============================================
# Análisis 3 — Ticket promedio por categoría
# ============================================

query_ticket_categoria = """
    SELECT
        p.categoria,
        ROUND(AVG(f.amount / NULLIF(f.qty, 0)), 2) AS ticket_promedio,
        SUM(f.amount)                               AS revenue_total,
        SUM(f.qty)                                  AS unidades_vendidas
    FROM fact_ventas f
    JOIN dim_producto p ON f.producto_id = p.producto_id
    GROUP BY p.categoria
    ORDER BY ticket_promedio DESC
"""

df_ticket = pd.read_sql(query_ticket_categoria, conn)

print("TICKET PROMEDIO POR CATEGORÍA:")
print(df_ticket.to_string(index=False))
print("=" * 50)


# ============================================
# Análisis 4 — Revenue por canal de venta
# ============================================

query_revenue_canal = """
    SELECT
        e.ship_service_level        AS canal,
        SUM(f.amount)               AS revenue_total,
        COUNT(*)                    AS total_ordenes,
        ROUND(AVG(f.amount), 2)     AS ticket_promedio
    FROM fact_ventas f
    JOIN dim_envio e ON f.envio_id = e.envio_id
    GROUP BY e.ship_service_level
    ORDER BY revenue_total DESC
"""

df_canal = pd.read_sql(query_revenue_canal, conn)

print("REVENUE POR CANAL DE VENTA:")
print(df_canal.to_string(index=False))

# Cerramos la conexión al finalizar todos los análisis
conn.close()
print("\nConexión cerrada.")
print("=" * 50)