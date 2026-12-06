"""Crea el ejecutable de PyAventura para el sistema actual (Linux, Windows o macOS)
con PyInstaller. Lo usa GitHub Actions para los releases.

Uso:  pip install pyinstaller numpy pandas
      python herramientas/empaquetar.py
Resultado en dist/: PyAventura-linux, PyAventura-windows.exe o PyAventura-macos.zip
"""
import importlib.util
import os
import shutil
import subprocess
import sys
from pathlib import Path

import PyInstaller.__main__

RAIZ = Path(__file__).resolve().parent.parent
DIST = RAIZ / "dist"

# Los programas de los estudiantes pueden importar cualquier módulo de Python: como
# la app no los importa, PyInstaller no los incluiría solo. Se agregan todos menos
# los que no sirven para aprender (pruebas, instaladores, herramientas internas).
SIN_USO = ("test", "idlelib", "lib2to3", "ensurepip", "venv", "turtledemo", "pydoc_data",
           "distutils", "msilib", "tkinter.test", "unittest.test", "antigravity")


def modulos_estandar():
    nombres = []
    for nombre in sorted(sys.stdlib_module_names):
        if nombre.startswith("_") or nombre.split(".")[0] in SIN_USO:
            continue
        try:
            if importlib.util.find_spec(nombre) is not None:   # sin importarlo
                nombres.append(nombre)
        except (ImportError, ValueError):
            pass
    return nombres


def main():
    sep = os.pathsep
    args = [
        str(RAIZ / "main.py"),
        "--name", "PyAventura",
        "--windowed",
        "--noconfirm", "--clean",
        "--distpath", str(DIST), "--workpath", str(RAIZ / "build"), "--specpath", str(RAIZ / "build"),
        "--add-data", f"{RAIZ / 'assets'}{sep}assets",
        # Ícono del archivo en Windows y macOS (PyInstaller lo convierte con Pillow).
        "--icon", str(RAIZ / "assets" / "icono.png"),
        # rastreo.py lee el código de desglose.py para el paso a paso.
        "--add-data", f"{RAIZ / 'pyaventura' / 'desglose.py'}{sep}pyaventura",
        # NumPy y Pandas van incluidos: así las secciones 6 y 7 funcionan sin internet.
        "--hidden-import", "numpy", "--hidden-import", "pandas",
    ]
    for nombre in modulos_estandar():
        args += ["--hidden-import", nombre]
    # En macOS se arma una app (.app); en Linux y Windows, un solo archivo.
    args.append("--onedir" if sys.platform == "darwin" else "--onefile")
    PyInstaller.__main__.run(args)

    if sys.platform == "darwin":
        final = DIST / "PyAventura-macos.zip"
        subprocess.run(["ditto", "-c", "-k", "--keepParent", str(DIST / "PyAventura.app"), str(final)], check=True)
    elif sys.platform.startswith("win"):
        final = DIST / "PyAventura-windows.exe"
        shutil.move(DIST / "PyAventura.exe", final)
    else:
        final = DIST / "PyAventura-linux"
        shutil.move(DIST / "PyAventura", final)
        final.chmod(0o755)
    print("Listo:", final)


if __name__ == "__main__":
    main()
