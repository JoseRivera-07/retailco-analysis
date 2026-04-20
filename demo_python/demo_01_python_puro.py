import csv

# Paso 1: Importar el módulo csv para manejar archivos CSV
# El módulo csv permite leer y escribir archivos CSV de manera eficiente

# Paso 2: Abrir el archivo CSV en modo lectura con codificación UTF-8
# Es importante especificar la codificación para evitar problemas con caracteres especiales
with open("../Data/Sales_report.csv", "r", encoding="utf-8") as archivo:
    # Paso 3: Crear un lector de diccionarios que mapea cada fila a un diccionario
    # DictReader usa la primera fila como claves para los diccionarios
    lector = csv.DictReader(archivo)
    # Paso 4: Convertir el lector en una lista de diccionarios para acceso aleatorio
    # Esto carga todo el dataset en memoria, útil para datasets pequeños
    datos = list(lector)
    
print("")
print("")
print("============================================================")
# Paso 5: Imprimir el total de registros cargados
# len(datos) cuenta el número de filas leídas
print(f"Total de registro cargados: {len(datos)}")
# Paso 6: Mostrar un ejemplo del primer registro para verificar la estructura
print(f"Ejemplo del primer registro: {datos[0]}")
print("============================================================")
print("")
print("")

# Paso 7: Inicializar un acumulador para registros que fallaron la conversión
# Se usa una variable global dentro de la función para contar errores
registros_fallidos = 0

# Paso 8: Definir una función para convertir el campo Amount a float
# Maneja errores de conversión y cuenta los fallos
def convertir_amount(registro):
    global registros_fallidos
    try:
        # Intenta convertir el valor a float
        return float(registro["Amount"])
    except (ValueError, KeyError):
        # Si falla (valor no numérico o clave inexistente), incrementa contador y retorna 0.0
        registros_fallidos += 1
        return 0.0
    
# Paso 9: Usar comprensión de listas para convertir y sumar todos los Amounts
# La comprensión de listas aplica convertir_amount a cada registro y suma los resultados
total_ventas = sum([convertir_amount(r) for r in datos])
print("")
print("")
print("============================================================")
# Paso 10: Imprimir el total de ventas formateado con separadores de miles y 2 decimales
print(f"Total de ventas: ${total_ventas:,.2f}")
# Paso 11: Mostrar cuántos registros fallaron en la conversión
print(f"Registros que fallaron la conversión: {registros_fallidos}")
print("============================================================")
print("")
print("")

# =========================================================
# Paso 12: Filtar los 5 SKU con mayor cantidad vendida
# =========================================================

# Paso 13: Importar defaultdict para agrupar datos eficientemente
# defaultdict permite crear diccionarios con valores por defecto
from collections import defaultdict

# Paso 14: Inicializar un diccionario para acumular cantidad por SKU
qty_por_sku = defaultdict(int)

# Paso 15: Iterar sobre cada registro para agrupar por SKU
for registro in datos:
    try:
        # Convertir Qty a float primero, luego a int, y sumar al SKU correspondiente
        qty_por_sku[registro["SKU"]] += int(float(registro["Qty"]))
    except (ValueError, KeyError):
        # Si hay error en la conversión, ignorar el registro
        pass

# Paso 16: Ordenar los SKUs por cantidad descendente y tomar los primeros 5
# sorted() con key=lambda x: x[1] ordena por el segundo elemento (cantidad)
# reverse=True para orden descendente
top_5_sku = sorted(qty_por_sku.items(), key=lambda x: x[1], reverse=True)[:5]
print("")
print("============================================================")
print("Top 5 SKU por cantidad vendida:")
# Paso 17: Imprimir cada SKU del top 5 con su cantidad
for sku, qty in top_5_sku:
    print(f" {sku}: {qty} unidades")
print("============================================================")
print("")

# ===============================================
# Paso 18: Escribir ordenes_filtradas.csv
# ===============================================

# Paso 19: Crear un conjunto con los SKUs del top 5 para búsqueda eficiente
# Los conjuntos permiten búsqueda O(1) en promedio
top_5_skus = {sku for sku, _ in top_5_sku}

# Paso 20: Filtrar registros que pertenezcan al top 5 SKUs
# Comprensión de listas para crear nueva lista solo con registros relevantes
ordenes_filtradas = [r for r in datos if r["SKU"] in top_5_skus]

# Paso 21: Definir las columnas que se van a escribir en el nuevo CSV
columnas = ["Order ID", "SKU", "Amount", "Qty"]

# Paso 22: Abrir archivo de salida en modo escritura con codificación UTF-8
# newline="" evita líneas en blanco extra en Windows
with open("ordenes_filtradas.csv", "w", encoding="utf-8", newline="") as archivo_salida:
    # Paso 23: Crear un escritor de diccionarios con las columnas especificadas
    escritor = csv.DictWriter(archivo_salida, fieldnames=columnas, extrasaction="ignore")
    # Paso 24: Escribir la fila de encabezados
    escritor.writeheader()
    # Paso 25: Escribir todas las filas filtradas
    escritor.writerows(ordenes_filtradas)
    
# Paso 26: Imprimir confirmación del archivo generado
print(f"Archivo generado con {len(ordenes_filtradas)} registros.")
