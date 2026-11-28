from pathlib import Path
import pandas as pd

#Ruta del archivo original
RUTA_DATASET = Path("data/raw/comparativo_gastos_2022_2026.csv")

# Leer únicamente las primeras 10 filas
df = pd.read_csv(
    RUTA_DATASET,
    nrows=5,
    encoding="utf-8"
)

print("\n----COLUMNAS----")
print(df.columns.tolist())

print("\n----PRIMEROS REGISTROS----")
print(df.head().to_string())

print("\n----TIPOS DE DATOS----")
print(df.dtypes.to_string())

print("\n----PRIMEROS REGISTROS----")
print(df.isnull().sum().to_string())

print("\n----DIMENSIONES DE LA MUESTRA----")
print(df.shape)