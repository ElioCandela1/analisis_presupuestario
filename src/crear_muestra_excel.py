from pathlib import Path
import pandas as pd

RUTA_ENTRADA = Path("data/raw/comparativo_gastos_2022_2026.csv")
RUTA_SALIDA = Path("data/processed/muestra_gastos.xlsx")

df = pd.read_csv(RUTA_ENTRADA, nrows=100)
df.to_excel(RUTA_SALIDA, index=False)

print("Documento generado")
