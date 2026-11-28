"""Ejecuta el proyecto completo, de principio a fin.

Uso (desde la carpeta del proyecto):
    python src/main.py
"""
from analizar_datos import analizar
from config import RUTA_ORIGINAL
from limpiar_datos import limpiar
from reducir_dataset import reducir


def main():
    if not RUTA_ORIGINAL.exists():
        print(f"No encuentro el archivo original: {RUTA_ORIGINAL}")
        print("Cópialo en la carpeta data/raw/ y vuelve a ejecutar.")
        return

    print("=== PASO 1 de 3: reducir el dataset ===")
    reducir()
    print("\n=== PASO 2 de 3: limpiar los datos ===")
    limpiar()
    print("\n=== PASO 3 de 3: calcular los resúmenes ===")
    analizar()

    print("\nListo. Para ver el dashboard:")
    print("   python -m http.server 8000")
    print("   y abre http://localhost:8000/web/ en tu navegador")


if __name__ == "__main__":
    main()
