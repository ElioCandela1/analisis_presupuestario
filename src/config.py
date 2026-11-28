"""Rutas y valores que usan todos los scripts del proyecto.

Si quieres cambiar un año, una columna o un nombre de archivo,
cámbialo aquí y todos los scripts lo toman automáticamente.
"""
from pathlib import Path

# Carpeta raíz del proyecto (la que contiene src/, data/ y web/).
# Así las rutas funcionan sin importar desde qué carpeta ejecutes el script.
RAIZ = Path(__file__).resolve().parent.parent

DIR_RAW = RAIZ / "data" / "raw"
DIR_PROCESSED = RAIZ / "data" / "processed"

RUTA_ORIGINAL = DIR_RAW / "comparativo_gastos_2022_2026.csv"
RUTA_REDUCIDA = DIR_RAW / "comparativo_gastos_2023_2025.csv"
RUTA_LIMPIA = DIR_PROCESSED / "gastos_2023_2025_limpios.csv"
RUTA_MUESTRA = DIR_PROCESSED / "muestra_gastos.xlsx"

# Cantidad de filas que se leen a la vez del CSV grande (para no llenar la memoria).
CHUNK_SIZE = 200_000

# Años que se analizan. 2026 no se usa porque sus columnas son una copia de 2025.
# Para sumar 2022, basta con agregarlo a esta lista.
ANIOS = [2023, 2024, 2025]

# Columnas de texto por las que se agrupa el gasto.
DIMENSIONES = ["NIVEL_GOBIERNO_NOMBRE", "SECTOR_NOMBRE", "FUNCION_NOMBRE"]

# Montos que se analizan por cada año.
METRICAS = ["PIM", "DEVENGADO", "GIRADO"]

# Nombres de las columnas de montos en el CSV original: PIM_2023, DEVENGADO_2023, ...
COLS_METRICAS = [f"{m}_{a}" for a in ANIOS for m in METRICAS]
