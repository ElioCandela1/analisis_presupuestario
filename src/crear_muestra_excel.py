"""Herramienta rápida: guarda las primeras 100 filas del CSV original en Excel."""
import pandas as pd

from config import RUTA_MUESTRA, RUTA_ORIGINAL


def crear_muestra(entrada=RUTA_ORIGINAL, salida=RUTA_MUESTRA, filas=100):
    """Crea un Excel pequeño para revisar los datos a mano."""
    df = pd.read_csv(entrada, nrows=filas)
    salida.parent.mkdir(parents=True, exist_ok=True)
    df.to_excel(salida, index=False)
    print(f"Muestra guardada: {salida}")


if __name__ == "__main__":
    crear_muestra()
