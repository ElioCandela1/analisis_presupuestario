"""Paso 3: calcula los resúmenes que muestra el dashboard web.

Genera 4 archivos en data/processed/:
    gasto_por_anio.csv, gasto_por_funcion.csv, gasto_por_sector.csv, gasto_por_nivel.csv
"""
import pandas as pd

from config import DIR_PROCESSED, METRICAS, RUTA_LIMPIA


def agregar_metricas(tabla: pd.DataFrame) -> pd.DataFrame:
    """Añade diferencia y porcentajes a una tabla ya agrupada."""
    tabla = tabla.copy()
    tabla["diferencia_PIM_DEVENGADO"] = (tabla["PIM"] - tabla["DEVENGADO"]).round(2)
    # .where(... != 0) deja vacío el % cuando no hay presupuesto (evita dividir entre 0)
    tabla["%_ejecucion"] = (
        tabla["DEVENGADO"] / tabla["PIM"].where(tabla["PIM"] != 0) * 100
    ).round(2)
    tabla["%_girado_sobre_devengado"] = (
        tabla["GIRADO"] / tabla["DEVENGADO"].where(tabla["DEVENGADO"] != 0) * 100
    ).round(2)
    return tabla


def agrupar(df: pd.DataFrame, columnas: list) -> pd.DataFrame:
    """Suma PIM, DEVENGADO y GIRADO por las columnas indicadas y añade métricas."""
    tabla = df.groupby(columnas, as_index=False)[METRICAS].sum().round(2)
    return agregar_metricas(tabla)


def analizar(entrada=RUTA_LIMPIA, dir_salida=DIR_PROCESSED) -> dict:
    """Calcula las 4 tablas de resumen y las guarda en CSV."""
    print("Cargando datos limpios...")
    df = pd.read_csv(entrada, encoding="utf-8")
    print(f"   Filas: {len(df):,}")
    ultimo_anio = df["anio"].max()

    # ---------------- Total por año ----------------
    gasto_anio = agrupar(df, ["anio"])
    gasto_anio["crecimiento_%_devengado"] = (gasto_anio["DEVENGADO"].pct_change() * 100).round(2)

    print("\nTotal por año:")
    print(gasto_anio.to_string(index=False))

    # ---------------- Por función y año ----------------
    gasto_funcion = agrupar(df, ["anio", "FUNCION_NOMBRE"])

    # Participación: qué parte del devengado del año corresponde a cada función
    total_por_anio = gasto_anio.set_index("anio")["DEVENGADO"]
    gasto_funcion["participacion_%"] = (
        gasto_funcion["DEVENGADO"] / gasto_funcion["anio"].map(total_por_anio) * 100
    ).round(2)

    # Crecimiento del devengado de cada función respecto al año anterior
    gasto_funcion = gasto_funcion.sort_values(["FUNCION_NOMBRE", "anio"])
    gasto_funcion["crecimiento_%"] = (
        gasto_funcion.groupby("FUNCION_NOMBRE")["DEVENGADO"].pct_change() * 100
    ).round(2)

    print(f"\nTop 5 funciones por DEVENGADO ({ultimo_anio}):")
    top5 = gasto_funcion[gasto_funcion["anio"] == ultimo_anio].nlargest(5, "DEVENGADO")
    print(top5[["FUNCION_NOMBRE", "PIM", "DEVENGADO", "%_ejecucion", "participacion_%"]]
          .to_string(index=False))

    # ---------------- Por sector y año ----------------
    gasto_sector = agrupar(df, ["anio", "SECTOR_NOMBRE"])

    print(f"\nTop 5 sectores por DEVENGADO ({ultimo_anio}):")
    top5 = gasto_sector[gasto_sector["anio"] == ultimo_anio].nlargest(5, "DEVENGADO")
    print(top5[["SECTOR_NOMBRE", "PIM", "DEVENGADO", "%_ejecucion"]].to_string(index=False))

    # ---------------- Por nivel de gobierno y año ----------------
    gasto_nivel = agrupar(df, ["anio", "NIVEL_GOBIERNO_NOMBRE"])

    print("\nGasto por nivel de gobierno:")
    print(gasto_nivel.to_string(index=False))

    # ---------------- Guardar ----------------
    tablas = {
        "gasto_por_anio.csv": gasto_anio,
        "gasto_por_funcion.csv": gasto_funcion,
        "gasto_por_sector.csv": gasto_sector,
        "gasto_por_nivel.csv": gasto_nivel,
    }
    dir_salida.mkdir(parents=True, exist_ok=True)
    print("\nGuardando archivos...")
    for nombre, tabla in tablas.items():
        ruta = dir_salida / nombre
        tabla.to_csv(ruta, index=False, encoding="utf-8")
        print(f"   {ruta}  ({len(tabla):,} filas)")

    print("\nAnálisis terminado.")
    return tablas


if __name__ == "__main__":
    analizar()
