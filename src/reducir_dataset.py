from pathlib import Path
import pandas as pd

RUTA_ENTRADA = Path("data/raw/comparativo_gastos_2022_2026.csv")
RUTA_SALIDA = Path("data/raw/comparativo_gastos_2023_2025.csv")

COLS=[
    "KEY_VALUE",
    "NIVEL_GOBIERNO_NOMBRE",
    "SECTOR_NOMBRE",
    "FUNCION_NOMBRE",
    "PIM_2023", "DEVENGADO_2023", "GIRADO_2023",
    "PIM_2024", "DEVENGADO_2024", "GIRADO_2024",
    "PIM_2025", "DEVENGADO_2025", "GIRADO_2025",
]
CHUNK_SIZE = 200_000

COLS_METRICAS=[
    "PIM_2023", "DEVENGADO_2023", "GIRADO_2023",
    "PIM_2024", "DEVENGADO_2024", "GIRADO_2024",
    "PIM_2025", "DEVENGADO_2025", "GIRADO_2025",
]

primera = True
total_in = 0
total_out = 0

for i, chunk in enumerate(
    pd.read_csv(RUTA_ENTRADA, encoding="utf-8", low_memory=False,
                chunksize=CHUNK_SIZE, usecols=COLS),
    start=1,
):
    total_in += len(chunk)

    # 1. Asegurar numérico en métricas
    for c in COLS_METRICAS:
        chunk[c] = pd.to_numeric(chunk[c], errors="coerce").fillna(0)

    # 2. Descartar filas donde TODAS las métricas son 0
    chunk = chunk[chunk[COLS_METRICAS].sum(axis=1) != 0]

   # 3. Descartar duplicados dentro del chunk por KEY_VALUE
    chunk = chunk.drop_duplicates(subset="KEY_VALUE") 

    total_out += len(chunk)

     # 4. Escribir (header solo la primera vez)
    chunk.to_csv(
        RUTA_SALIDA,
        mode="w" if primera else "a",
        header=primera,
        index=False,
        encoding="utf-8",
    )

    primera = False

    if i % 5 == 0:
        print(f"chunk {i:>4} | in: {total_in:,} | out: {total_out:,}")

print(f"\n LISTO")
print(f"   Filas leídas:   {total_in:,}")
print(f"   Filas escritas: {total_out:,}")
print(f"   Archivo: {RUTA_SALIDA}")

