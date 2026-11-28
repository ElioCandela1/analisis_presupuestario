from pathlib import Path
from collections import defaultdict
import pandas as pd

RUTA_DATASET = Path("data/raw/comparativo_gastos_2022_2026.csv")
CHUNK_SIZE = 200_000

def diagnosticar_dataset(ruta:Path=RUTA_DATASET, chunk_size: int = CHUNK_SIZE) -> pd.DataFrame:
    """Carga el CSV completo y hace un diagnostico básico."""
    print(f"Diagnosticando: {ruta}")
    print(f"chunck_size = {chunk_size:,} filas\n")

    total_filas = 0
    nulos_acum = None
    sumas_montos = None
    tipos = None
    dups_intra_chunk = 0
    valores_unicos = defaultdict(set)

    # Columnas de dimensión de baja cardinalidad que se quiere inspeccionar
    cols_categoricas = [
        "NIVEL_GOBIERNO_NOMBRE",
        "TIPO_TRANSACCION",
        "CATEGORIA_GASTO_NOMBRE",
        "TIPO_RECURSO_NOMBRE",
    ]

    lector = pd.read_csv(
        ruta,
        encoding="utf-8",
        low_memory=False,
        chunksize=chunk_size,
    )

    for i, chunk in enumerate(lector, start=1):
        total_filas += len(chunk)

        #Tipos: Solo del primer chunk
        if tipos is None:
            tipos = chunk.dtypes

        #Nulos acumulados
        if nulos_acum is None:
            nulos_acum = chunk.isnull().sum()
        else:
            nulos_acum += chunk.isnull().sum()

        #Suma de columnas de montos(solo las que empiezan con PIA/PIM_/etc.)
        cols_montos = [c for c in chunk.columns if any(
            c.startswith(p) for p in ("PIA_", "PIM_", "DEVENGADO_", "GIRADO_",
                                      "CERTIFICADO_", "COMPROMETIDO_")
        )]

        if sumas_montos is None:
            sumas_montos = chunk[cols_montos].sum(numeric_only=True)
        else:
            sumas_montos += chunk[cols_montos].sum(numeric_only=True)

        #Duplicados intra-chunk
        if "KEY_VALUE" in chunk.columns:
            dups_intra_chunk += chunk["KEY_VALUE"].duplicated().sum()

        # Valores únicos (solo categóricas de baja cardinalidad)
        for col in cols_categoricas:
            if col in chunk.columns:
                valores_unicos[col].update(chunk[col].dropna().unique())

        if i % 5 == 0:
            print(f"chunk {i:>4} | filas acumuladas: {total_filas:,}")

    #=====REPORTE======

    print("\n" + "=" * 60)
    print(f"TOTAL FILAS: {total_filas:,}")
    print(f"TOTAL COLUMNAS: {len(tipos)}")
    print("=" * 60)

    print(f"\n KEY_VALUE duplicado intra-chunk: {dups_intra_chunk:,}")

    nulos_con_datos = nulos_acum[nulos_acum > 0].sort_values(ascending=False)
    if len(nulos_con_datos) == 0:
        print("\n No hay valores nulos en ninguna columna.")
    else:
        print(f"\n Columnas con nulos ({len(nulos_con_datos)}):")
        print(nulos_con_datos.to_string())

    print("\n Suma por columna de montos (años con datos reales se ven aquí):")
    print(sumas_montos.sort_index().to_string())

    print("\n Valores únicos en categóricas clave:")
    for col, vals in valores_unicos.items():
        muestra = sorted(vals)[:8]
        print(f"  {col}: {len(vals)} únicos → {muestra}{'...' if len(vals) > 8 else ''}")

    print("\n Tipos de datos (primer chunk):")
    print(tipos.to_string())

    return {
        "total_filas": total_filas,
        "nulos": nulos_acum,
        "sumas_montos": sumas_montos,
        "valores_unicos": dict(valores_unicos),
        "tipos": tipos,
    }

if __name__ == "__main__":
    diagnosticar_dataset()