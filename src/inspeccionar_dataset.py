"""Herramienta rápida: muestra las primeras filas del CSV original."""
import pandas as pd

from config import RUTA_ORIGINAL


def inspeccionar(ruta=RUTA_ORIGINAL, filas=5):
    """Lee solo unas pocas filas para ver columnas, tipos y ejemplos."""
    df = pd.read_csv(ruta, nrows=filas, encoding="utf-8")

    print("\n---- COLUMNAS ----")
    print(df.columns.tolist())

    print("\n---- PRIMEROS REGISTROS ----")
    print(df.head().to_string())

    print("\n---- TIPOS DE DATOS ----")
    print(df.dtypes.to_string())

    print("\n---- NULOS EN LA MUESTRA ----")
    print(df.isnull().sum().to_string())

    print("\n---- DIMENSIONES DE LA MUESTRA ----")
    print(df.shape)


if __name__ == "__main__":
    inspeccionar()
