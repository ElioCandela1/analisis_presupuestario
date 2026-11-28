"""Paso 2: limpia el CSV reducido y lo pasa a formato largo.

Formato ancho (una fila, muchos años):
    SECTOR | PIM_2023 | PIM_2024 | ...
Formato largo (una fila por año):
    SECTOR | anio | PIM
"""
import pandas as pd

from config import ANIOS, DIMENSIONES, METRICAS, RUTA_LIMPIA, RUTA_REDUCIDA


def limpiar(entrada=RUTA_REDUCIDA, salida=RUTA_LIMPIA) -> pd.DataFrame:
    """Limpia los textos, convierte a formato largo y guarda el resultado."""
    print("Cargando dataset reducido...")
    df = pd.read_csv(entrada, encoding="utf-8", low_memory=False)
    print(f"   Filas: {len(df):,} x Columnas: {df.shape[1]}")

    # ---------------- Limpiar textos ----------------
    for col in DIMENSIONES:
        df[col] = df[col].astype(str).str.strip()

    # Los gobiernos locales vienen sin sector: se usa el nivel de gobierno como sector
    sin_sector = df["SECTOR_NOMBRE"] == ""
    df.loc[sin_sector, "SECTOR_NOMBRE"] = df.loc[sin_sector, "NIVEL_GOBIERNO_NOMBRE"]
    print(f"   Filas sin sector completadas: {sin_sector.sum():,}")

    # ---------------- Formato ancho -> largo ----------------
    print("Convirtiendo a formato largo...")
    trozos = []
    for anio in ANIOS:
        cols_anio = [f"{m}_{anio}" for m in METRICAS]
        sub = df[DIMENSIONES + cols_anio].copy()
        sub = sub.rename(columns={f"{m}_{anio}": m for m in METRICAS})
        sub["anio"] = anio
        trozos.append(sub)

    largo = pd.concat(trozos, ignore_index=True)
    largo[METRICAS] = largo[METRICAS].round(2)

    # ---------------- Guardar ----------------
    salida.parent.mkdir(parents=True, exist_ok=True)
    largo.to_csv(salida, index=False, encoding="utf-8")

    print(f"\nGuardado: {salida}")
    print(f"   Filas finales: {len(largo):,}")
    print("\nFilas por año:")
    print(largo["anio"].value_counts().sort_index().to_string())
    return largo


if __name__ == "__main__":
    limpiar()
