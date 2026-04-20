import csv

#Abirmos el archivo en modo lectura con la codificación correcta
with open("../Data/Sales_report.csv", "r", encoding="utf-8") as archivo:
    lector = csv.DictReader(archivo)
    datos = list(lector)
    
print("")
print("")
print("============================================================")
print(f"Total de registro cargados: {len(datos)}")
print(f"Ejemplo del primer registro: {datos[0]}")
print("============================================================")
print("")
print("")

# Acumulador de registros que fallaron
registros_fallidos = 0

def convertir_amount(registro):
    global registros_fallidos
    try:
        return float(registro["Amount"])
    except (ValueError, KeyError):
        registros_fallidos += 1
        return 0.0
    
# Comprensión de listas: convierte   y suma en una sola línea
total_ventas = sum([convertir_amount(r) for r in datos])
print("")
print("")
print("============================================================")
print(f"Total de ventas: ${total_ventas:,.2f}")
print(f"Registros que fallaron la conversión: {registros_fallidos}")
print("============================================================")
print("")
print("")

# =========================================================
# Paso 3 -- Filtar los 5 SKU con mayor cantidad vendida
# =========================================================

from collections import defaultdict

# Agrupamos la cantidad total vendida por SKU
qty_por_sku = defaultdict(int)

for registro in datos:
    try:
        qty_por_sku[registro["SKU"]] += int(float(registro["Qty"]))
    except (ValueError, KeyError):
        pass

# Ordenamos de mayor a menor y tomamos los primeros 5
top_5_sku = sorted(qty_por_sku.items(), key=lambda x: x[1], reverse=True)[:5]
print("")
print("============================================================")
print("Top 5 SKU por cantidad vendida:")
for sku, qty in top_5_sku:
    print(f" {sku}: {qty} unidades")
print("============================================================")
print("")

# ===============================================
# Paso 4 -- Escribir ordenes_filtradas.csv
# ===============================================

# Extraemos los SKU del top 5 en un conjunto para búsqueda eficiente
top_5_skus = {sku for sku, _ in top_5_sku}

# Filtramos solo los registros cuyo SKU esté en el top 5
ordenes_filtradas = [r for r in datos if r["SKU"] in top_5_skus]

# Escribimos el nuevo CSV con solo las columnas requeridas
columnas = ["Order ID", "SKU", "Amount", "Qty"]

with open("ordenes_filtradas.csv", "w", encoding="utf-8", newline="") as archivo_salida:
    escritor = csv.DictWriter(archivo_salida, fieldnames=columnas, extrasaction="ignore")
    escritor.writeheader()
    escritor.writerows(ordenes_filtradas)
    
print(f"Archivo generado con {len(ordenes_filtradas)} registros.")
