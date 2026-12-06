"""Detecta e instala NumPy y Pandas para las secciones de análisis de datos.

Se instalan en una carpeta propia de la app (datos/librerias) con
`pip install --target`, así no hacen falta permisos de administrador ni se
modifica el Python del sistema. La ventana de la app NUNCA importa pandas:
solo lo usa el proceso que ejecuta el código del estudiante, por eso la app
sigue siendo ligera.
"""
import os
import subprocess
import sys

from .config import EJECUTABLE, LIBRERIAS

NECESARIAS = ("numpy", "pandas")
_disponibles = None  # caché: una vez encontradas no se vuelve a revisar


def _flags():
    return {"creationflags": 0x08000000} if os.name == "nt" else {}


def disponibles():
    global _disponibles
    if _disponibles:
        return True
    codigo = ("import sys; sys.path.insert(0, sys.argv[1]); "
              + "; ".join(f"import {m}" for m in NECESARIAS))
    try:
        r = subprocess.run([sys.executable, "-I", "-c", codigo, str(LIBRERIAS)],
                           capture_output=True, timeout=60, **_flags())
        _disponibles = r.returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        _disponibles = False
    return _disponibles


def instalar():
    """Instala con pip. Devuelve (ok, mensaje). Puede tardar varios minutos."""
    global _disponibles
    if EJECUTABLE:   # el ejecutable ya trae NumPy y Pandas; no tiene pip
        return False, "Esta versión no puede instalar librerías. Descarga de nuevo PyAventura."
    LIBRERIAS.mkdir(parents=True, exist_ok=True)
    try:
        r = subprocess.run([sys.executable, "-m", "pip", "install", "--target", str(LIBRERIAS),
                            "--upgrade", "--disable-pip-version-check", "--no-input", *NECESARIAS],
                           capture_output=True, text=True, timeout=1800, **_flags())
    except FileNotFoundError:
        return False, "No se encontró Python para instalar."
    except subprocess.TimeoutExpired:
        return False, "La instalación tardó demasiado. Revisa la conexión a internet."
    _disponibles = None
    if r.returncode == 0 and disponibles():
        return True, "¡NumPy y Pandas están listos!"
    salida = (r.stderr or r.stdout or "").strip().splitlines()
    detalle = "\n".join(salida[-4:])
    if "No module named pip" in (r.stderr or ""):
        detalle = "Este Python no tiene pip. En Linux: sudo apt install python3-pip"
    return False, detalle or "No se pudo instalar."


COMANDO_MANUAL = f'"{sys.executable}" -m pip install --target "{LIBRERIAS}" numpy pandas'
