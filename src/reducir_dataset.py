"""Paso 1: reduce el CSV original a las columnas y años que se analizan.

- Quita las filas que son copias exactas de otra fila.
- Se queda solo con las columnas necesarias.
- Quita las filas donde todos los montos son 0.
"""
import pandas as pd

from config import CHUNK_SIZE, COLS_METRICAS, DIMENSIONES, RUTA_ORIGINAL, RUTA_REDUCIDA

COLUMNAS = ["KEY_VALUE"] + DIMENSIONES + COLS_METRICAS


def reducir(entrada=RUTA_ORIGINAL, salida=RUTA_REDUCIDA, chunk_size=CHUNK_SIZE):
    """Lee el CSV grande por partes y escribe la versión reducida."""
    total_in = 0
    total_out = 0
    duplicados = 0

    lector = pd.read_csv(entrada, encoding="utf-8", low_memory=False, chunksize=chunk_size)

    for i, chunk in enumerate(lector, start=1):
        total_in += len(chunk)

        # 1. Quitar filas idénticas en TODAS las columnas (antes de recortar columnas).
        #    Una KEY_VALUE repetida con montos distintos NO se borra: es otro registro.
        antes = len(chunk)
        chunk = chunk.drop_duplicates()
        duplicados += antes - len(chunk)

        # 2. Quedarse solo con las columnas que se usan
        chunk = chunk[COLUMNAS].copy()

        # 3. Asegurar que los montos sean números (lo que no se pueda leer queda en 0)
        for c in COLS_METRICAS:
            chunk[c] = pd.to_numeric(chunk[c], errors="coerce").fillna(0)

        # 4. Quitar filas donde todos los montos son 0
        chunk = chunk[chunk[COLS_METRICAS].abs().sum(axis=1) != 0]

        total_out += len(chunk)

        # 5. Escribir: el primer chunk crea el archivo con encabezado, los demás se añaden
        chunk.to_csv(
            salida,
            mode="w" if i == 1 else "a",
            header=(i == 1),
            index=False,
            encoding="utf-8",
        )

        if i % 5 == 0:
            print(f"chunk {i:>4} | in: {total_in:,} | out: {total_out:,}")

    print("\nReducción lista")
    print(f"   Filas leídas:          {total_in:,}")
    print(f"   Duplicados exactos:    {duplicados:,}")
    print(f"   Filas escritas:        {total_out:,}")
    print(f"   Archivo: {salida}")


if __name__ == "__main__":
    reducir()
