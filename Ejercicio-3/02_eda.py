import pandas as pd

# Cargamos el dataset
df = pd.read_csv("../Data/Sales_report.csv")

# Dimensiones del dataset 
print("=" * 50)
print(f"SHAPE: {df.shape[0]} filas x {df.shape[1]} columnas")

# Tipo de dato por columna
print("\nTIPOS DE DATOS POR COLUMNA:")
print(f"{df.dtypes}")

# Porcentaje de nulos por columna
print("\nPORCENTAJE DE NULOS POR COLUMNA:")
nulos = (df.isnull().sum() / len(df) *100).round(2)
print(nulos[nulos >0])
print("=" * 50)

# ==================================================
# Paso 2 - Identifación de problemas de calidad
# ==================================================

# Problema 1: Date tiene tipo de dato incorrecto
print("PROBLEMA 1 -- Date como string:")
print(f"   Tipo  actual:{df['Date'].dtype}")
print(f"   Ejemplo: {df['Date'].iloc[0]}")

# Problema 2: ship-postal-code como float en lugar de string
print("\nPROBLEMA 2 - ship-postal-code como float:")
print(f"   Tipo actual: {df['ship-postal-code'].dtype}")
print(f"   Ejemplo: {df['ship-postal-code'].iloc[0]}")

# Problema 3: fulfilled-by con demasiados nulos
print("\nPROBLEMA 3 - fullfiled-by casi vacía:")
print(f"   Nulos: {df['fulfilled-by'].isnull().sum()} ({df['fulfilled-by'].isnull().mean()*100:.2f}%)")

# Problema 4: filas con Amount y currency nulos simultáneamente
print("\nPROBLEMA 4 — filas sin Amount ni currency:")
filas_sin_amount = df[df['Amount'].isnull() & df['currency'].isnull()]
print(f"  Filas afectadas: {len(filas_sin_amount)}")

# Problema 5: columna Unnamed: 22 sin valor
print("\nPROBLEMA 5 — Unnamed: 22 es basura:")
print(f"  Valores únicos: {df['Unnamed: 22'].value_counts()}")
print(f"  Nulos: {df['Unnamed: 22'].isnull().sum()}")

# ============================================
# Paso 3 - Estadísticas descriptivas
# ============================================

columnas_numericas = ["Amount", "Qty", "ship-postal-code"]

print("\nESTADÍSTICAS DESCRIPTIVAS:")
print("=" * 50)
print(df[columnas_numericas].describe().round(2))

# Verificación adicional: valores imposibles
print("\nVALORES IMPOSIBLES:")
print(f"  Amount <= 0: {len(df[df['Amount'] <= 0])}")
print(f"  Qty <= 0: {len(df[df['Qty'] <= 0])}")
print("=" * 50)