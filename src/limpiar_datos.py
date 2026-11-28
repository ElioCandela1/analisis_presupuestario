from pathlib import Path
import pandas as pd

RUTA_ENTRADA = Path("data/raw/comparativo_gastos_2023_2025.csv")
RUTA_SALIDA = Path("data/processed/gastos_2023_2025_limpios.csv")

ANIOS = [2023, 2024, 2025]
COLS_DIM = [
    "NIVEL_GOBIERNO_NOMBRE",
    "SECTOR_NOMBRE",
    "FUNCION_NOMBRE",
]
METRICAS = ["PIM", "DEVENGADO", "GIRADO"]

print("Cargando dataset reducido...")
df = pd.read_csv(RUTA_ENTRADA, encoding="utf-8", low_memory=False)
print(f"   Filas: {len(df):,} × Columnas: {df.shape[1]}")

#-----------------------Limpiar datos faltantes-------------------------------------------
df.dropna(inplace=True)

#---------------------- Cambiar de formato ancho a largo----------------------------------
print("Convirtiendo a formato largo...")
trozos = []
for a in ANIOS:
    cols_a = [f"{m}_{a}" for m in METRICAS]
    sub = df[COLS_DIM + cols_a].copy()
    sub = sub.rename(columns={f"{m}_{a}": m for m in METRICAS})
    sub["anio"] = a
    trozos.append(sub)

largo = pd.concat(trozos, ignore_index=True)
print(f"   Filas en formato largo: {len(largo):,}")

#--------------------------Redondear montos------------------------------------------------
for c in ["PIM", "DEVENGADO", "GIRADO"]:
    largo[c] = largo[c].round(2)

#-------------------------------Guardar---------------------------------------------------
RUTA_SALIDA.parent.mkdir(parents=True, exist_ok=True)
largo.to_csv(RUTA_SALIDA, index=False, encoding="utf-8")
print(f"\n Guardado: {RUTA_SALIDA}")
print(f"   Filas finales: {len(largo):,}")
print(f"\n Vista previa:")
print(largo.head().to_string())
print(f"\n Filas por año:")
print(largo["anio"].value_counts().sort_index().to_string())