"""Diagnóstico (opcional): revisa el CSV original antes de procesarlo.

Lee el archivo por partes (chunks) y muestra: total de filas, nulos,
sumas de montos por año, duplicados y valores únicos de algunas columnas.
"""
from collections import defaultdict

import pandas as pd

from config import CHUNK_SIZE, RUTA_ORIGINAL

COLS_CATEGORICAS = [
    "NIVEL_GOBIERNO_NOMBRE",
    "TIPO_TRANSACCION",
    "CATEGORIA_GASTO_NOMBRE",
    "TIPO_RECURSO_NOMBRE",
]
PREFIJOS_MONTOS = ("PIA_", "PIM_", "DEVENGADO_", "GIRADO_", "CERTIFICADO_", "COMPROMETIDO_")


def diagnosticar_dataset(ruta=RUTA_ORIGINAL, chunk_size=CHUNK_SIZE) -> dict:
    """Recorre el CSV completo y devuelve un resumen del diagnóstico."""
    print(f"Diagnosticando: {ruta}")
    print(f"chunk_size = {chunk_size:,} filas\n")

    total_filas = 0
    tipos = None
    dups_clave = 0
    dups_exactos = 0
    # Resultados de cada chunk; al final se suman todos
    nulos_chunks = []
    vacios_chunks = []
    montos_chunks = []
    valores_unicos = defaultdict(set)

    lector = pd.read_csv(ruta, encoding="utf-8", low_memory=False, chunksize=chunk_size)

    for i, chunk in enumerate(lector, start=1):
        total_filas += len(chunk)

        # Los tipos de datos se toman solo del primer chunk
        if tipos is None:
            tipos = chunk.dtypes

        nulos_chunks.append(chunk.isnull().sum())

        # Textos con solo espacios: no cuentan como nulos, pero están vacíos
        cols_texto = [c for c in chunk.columns if c.endswith("_NOMBRE")]
        textos = chunk[cols_texto].astype(str)
        vacios_chunks.append((textos.apply(lambda col: col.str.strip()) == "").sum())

        cols_montos = [c for c in chunk.columns if c.startswith(PREFIJOS_MONTOS)]
        montos_chunks.append(chunk[cols_montos].sum())

        # Misma KEY_VALUE en varias filas vs. filas idénticas en todas sus columnas
        dups_clave += chunk["KEY_VALUE"].duplicated().sum()
        dups_exactos += chunk.duplicated().sum()

        for col in COLS_CATEGORICAS:
            valores_unicos[col].update(chunk[col].dropna().unique())

        if i % 5 == 0:
            print(f"chunk {i:>4} | filas acumuladas: {total_filas:,}")

    # Sumar los resultados de todos los chunks (columna por columna)
    nulos = pd.concat(nulos_chunks, axis=1).sum(axis=1)
    vacios = pd.concat(vacios_chunks, axis=1).sum(axis=1)
    sumas_montos = pd.concat(montos_chunks, axis=1).sum(axis=1)

    # ===== REPORTE =====
    print("\n" + "=" * 60)
    print(f"TOTAL FILAS: {total_filas:,}")
    print(f"TOTAL COLUMNAS: {len(tipos)}")
    print("=" * 60)

    print(f"\nKEY_VALUE repetida (dentro de cada chunk): {dups_clave:,}")
    print(f"Filas idénticas en todas las columnas:     {dups_exactos:,}")
    print("  -> En la limpieza solo se eliminan las filas idénticas.")

    print("\nNulos por columna:")
    print(nulos[nulos > 0].to_string() if nulos.sum() > 0 else "  ninguno")

    print("\nTextos vacíos (solo espacios) por columna:")
    print(vacios[vacios > 0].to_string() if vacios.sum() > 0 else "  ninguno")

    print("\nSuma por columna de montos:")
    print(sumas_montos.sort_index().to_string())

    print("\nValores únicos en categóricas clave:")
    for col, vals in valores_unicos.items():
        muestra = sorted(vals)[:8]
        print(f"  {col}: {len(vals)} únicos -> {muestra}{'...' if len(vals) > 8 else ''}")

    print("\nTipos de datos (primer chunk):")
    print(tipos.to_string())

    return {
        "total_filas": total_filas,
        "nulos": nulos,
        "vacios": vacios,
        "sumas_montos": sumas_montos,
        "duplicados_clave": dups_clave,
        "duplicados_exactos": dups_exactos,
        "valores_unicos": dict(valores_unicos),
        "tipos": tipos,
    }


if __name__ == "__main__":
    diagnosticar_dataset()
