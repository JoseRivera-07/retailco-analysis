import pandas as pd

# Paso 1: Importar pandas con alias pd
# Pandas es la librería principal para análisis de datos en Python

# Paso 2: Cargar el dataset desde un archivo CSV
# pd.read_csv() lee el archivo y lo convierte en un DataFrame
df = pd.read_csv("../Data/Sales_report.csv")

# Paso 3: Mostrar las dimensiones del dataset (filas, columnas)
# df.shape es un atributo que retorna una tupla con el número de filas y columnas
print("=" * 50)
print(f"SHAPE: {df.shape[0]} filas x {df.shape[1]} columnas")

# Paso 4: Mostrar los tipos de dato asignados por Pandas a cada columna
# df.dtypes retorna una Serie con el tipo de dato de cada columna
print("\nTIPOS DE DATOS POR COLUMNA:")
print(f"{df.dtypes}")

# Paso 5: Calcular y mostrar el porcentaje de nulos por columna
# df.isnull().sum() cuenta nulos por columna, dividido por len(df) da porcentaje
print("\nPORCENTAJE DE NULOS POR COLUMNA:")
nulos = (df.isnull().sum() / len(df) *100).round(2)
print(nulos[nulos >0])  # Solo mostrar columnas con nulos
print("=" * 50)

# ==================================================
# Paso 6: Identificación de problemas de calidad
# ==================================================

# Problema 1: Verificar que Date tiene tipo de dato incorrecto
print("PROBLEMA 1 -- Date como string:")
# df['Date'].dtype retorna el tipo de dato de la columna Date
print(f"   Tipo  actual:{df['Date'].dtype}")
# df['Date'].iloc[0] accede al primer valor de la columna Date por posición
print(f"   Ejemplo: {df['Date'].iloc[0]}")

# Problema 2: Verificar que ship-postal-code está como float en lugar de string
print("\nPROBLEMA 2 - ship-postal-code como float:")
print(f"   Tipo actual: {df['ship-postal-code'].dtype}")
print(f"   Ejemplo: {df['ship-postal-code'].iloc[0]}")

# Problema 3: Verificar que fulfilled-by tiene demasiados nulos
print("\nPROBLEMA 3 - fullfiled-by casi vacía:")
# df['fulfilled-by'].isnull().sum() cuenta nulos en la columna
print(f"   Nulos: {df['fulfilled-by'].isnull().sum()} ({df['fulfilled-by'].isnull().mean()*100:.2f}%)")

# Problema 4: Identificar filas con Amount y currency nulos simultáneamente
print("\nPROBLEMA 4 — filas sin Amount ni currency:")
# Filtrar filas donde Amount Y currency son nulos
filas_sin_amount = df[df['Amount'].isnull() & df['currency'].isnull()]
print(f"  Filas afectadas: {len(filas_sin_amount)}")

# Problema 5: Verificar la columna Unnamed: 22 sin valor analítico
print("\nPROBLEMA 5 — Unnamed: 22 es basura:")
# df['Unnamed: 22'].value_counts() muestra frecuencia de valores únicos
print(f"  Valores únicos: {df['Unnamed: 22'].value_counts()}")
print(f"  Nulos: {df['Unnamed: 22'].isnull().sum()}")

# ============================================
# Paso 7: Estadísticas descriptivas
# ============================================

# Definir columnas numéricas para análisis
columnas_numericas = ["Amount", "Qty", "ship-postal-code"]

print("\nESTADÍSTICAS DESCRIPTIVAS:")
print("=" * 50)
# df.describe() muestra estadísticas descriptivas (count, mean, std, min, 25%, 50%, 75%, max)
print(df[columnas_numericas].describe().round(2))

# Verificación adicional: valores imposibles
print("\nVALORES IMPOSIBLES:")
# Contar registros donde Amount es cero o negativo
print(f"  Amount <= 0: {len(df[df['Amount'] <= 0])}")
# Contar registros donde Qty es cero o negativo
print(f"  Qty <= 0: {len(df[df['Qty'] <= 0])}")
print("=" * 50)
