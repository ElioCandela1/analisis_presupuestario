from pathlib import Path
import pandas as pd

RUTA_ENTRADA = Path("data/processed/gastos_2023_2025_limpios.csv")
DIR_SALIDA   = Path("data/processed")

print("Cargando datos limpios...")
df = pd.read_csv(RUTA_ENTRADA, encoding="utf-8")
print(f"   Filas: {len(df):,}")


def agregar_metricas(tabla: pd.DataFrame) -> pd.DataFrame:
    """Añade diferencia y % de ejecución a una tabla ya agrupada."""
    tabla["diferencia_PIM_DEVENGADO"] = (tabla["PIM"] - tabla["DEVENGADO"]).round(2)
    tabla["%_ejecucion"] = (
        tabla["DEVENGADO"] / tabla["PIM"].replace(0, pd.NA) * 100
    ).round(2).fillna(0)
    tabla["%_girado_sobre_devengado"] = (
        tabla["GIRADO"] / tabla["DEVENGADO"].replace(0, pd.NA) * 100
    ).round(2).fillna(0)
    return tabla


# ------------------TOTAL POR AÑO  (PIM, DEVENGADO, GIRADO)---------------------------

gasto_anio = (
    df.groupby("anio", as_index=False)[["PIM", "DEVENGADO", "GIRADO"]]
    .sum()
    .round(2)
)
gasto_anio = agregar_metricas(gasto_anio)

# Crecimiento del DEVENGADO año a año
gasto_anio["crecimiento_%_devengado"] = (
    gasto_anio["DEVENGADO"].pct_change() * 100
).round(2)

print("\n Total por año (PIM / DEVENGADO / GIRADO):")
print(gasto_anio.to_string(index=False))


# --------------------------POR FUNCIÓN Y AÑO--------------------------------------------

gasto_funcion = (
    df.groupby(["anio", "FUNCION_NOMBRE"], as_index=False)[["PIM", "DEVENGADO", "GIRADO"]]
    .sum()
    .round(2)
)
gasto_funcion = agregar_metricas(gasto_funcion)

# Participación del DEVENGADO de cada función en el total del año
totales_dev = gasto_anio.set_index("anio")["DEVENGADO"]
gasto_funcion["participacion_%"] = (
    gasto_funcion["DEVENGADO"] / gasto_funcion["anio"].map(totales_dev) * 100
).round(2)

# Crecimiento del DEVENGADO por función
gasto_funcion = gasto_funcion.sort_values(["FUNCION_NOMBRE", "anio"])
gasto_funcion["crecimiento_%"] = (
    gasto_funcion.groupby("FUNCION_NOMBRE")["DEVENGADO"].pct_change() * 100
).round(2)

print("\nTop 5 funciones por DEVENGADO (2025):")
top5 = gasto_funcion[gasto_funcion["anio"] == 2025].nlargest(5, "DEVENGADO")
print(top5[["FUNCION_NOMBRE", "PIM", "DEVENGADO", "%_ejecucion", "participacion_%"]]
      .to_string(index=False))


# -------------------------------POR SECTOR Y AÑO--------------------------------------------
gasto_sector = (
    df.groupby(["anio", "SECTOR_NOMBRE"], as_index=False)[["PIM", "DEVENGADO", "GIRADO"]]
    .sum()
    .round(2)
)
gasto_sector = agregar_metricas(gasto_sector)

print("\nTop 5 sectores por DEVENGADO (2025):")
top5_sect = gasto_sector[gasto_sector["anio"] == 2025].nlargest(5, "DEVENGADO")
print(top5_sect[["SECTOR_NOMBRE", "PIM", "DEVENGADO", "%_ejecucion"]]
      .to_string(index=False))


# -----------------------------POR NIVEL DE GOBIERNO Y AÑO---------------------------------
gasto_nivel = (
    df.groupby(["anio", "NIVEL_GOBIERNO_NOMBRE"], as_index=False)[["PIM", "DEVENGADO", "GIRADO"]]
    .sum()
    .round(2)
)
gasto_nivel = agregar_metricas(gasto_nivel)

print("\n Gasto por nivel de gobierno:")
print(gasto_nivel.to_string(index=False))


# GUARDAR
DIR_SALIDA.mkdir(parents=True, exist_ok=True)

archivos = {
    "gasto_por_anio.csv":    gasto_anio,
    "gasto_por_funcion.csv": gasto_funcion,
    "gasto_por_sector.csv":  gasto_sector,
    "gasto_por_nivel.csv":   gasto_nivel,
}

print("\nGuardando archivos...")
for nombre, tabla in archivos.items():
    ruta = DIR_SALIDA / nombre
    tabla.to_csv(ruta, index=False, encoding="utf-8")
    print(f"   {ruta}  ({len(tabla):,} filas)")

print("\n Análisis terminado.")