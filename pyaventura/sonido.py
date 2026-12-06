"""Efectos de sonido sin librerías externas.

- Windows: winsound (viene con Python).
- Linux: paplay / pw-play / aplay (el primero que exista).
- macOS: afplay.
Los sonidos se reproducen en segundo plano y nunca frenan la interfaz. Si no
hay reproductor disponible, la app sigue funcionando en silencio.
"""
import os
import shutil
import subprocess
import sys
import time

from .config import ASSETS

CARPETA = ASSETS / "sonidos"
activo = True
_ultimo = {}          # nombre -> momento en que sonó (evita repeticiones pegadas)
_reproductor = None   # se detecta una sola vez


def _detectar():
    global _reproductor
    if _reproductor is not None:
        return _reproductor
    if sys.platform.startswith("win"):
        _reproductor = "winsound"
    elif sys.platform == "darwin":
        _reproductor = ["afplay"] if shutil.which("afplay") else ""
    else:
        for cmd in (["paplay"], ["pw-play"], ["aplay", "-q"]):
            if shutil.which(cmd[0]):
                _reproductor = cmd
                break
        else:
            _reproductor = ""
    return _reproductor


def reproducir(nombre):
    """Reproduce assets/sonidos/<nombre>.wav sin bloquear."""
    if not activo:
        return
    ahora = time.monotonic()
    if ahora - _ultimo.get(nombre, 0) < 0.08:
        return
    _ultimo[nombre] = ahora
    ruta = CARPETA / f"{nombre}.wav"
    if not ruta.exists():
        return
    reproductor = _detectar()
    try:
        if reproductor == "winsound":
            import winsound
            winsound.PlaySound(str(ruta), winsound.SND_FILENAME | winsound.SND_ASYNC | winsound.SND_NODEFAULT)
        elif reproductor:
            extra = {"creationflags": 0x08000000} if os.name == "nt" else {}
            subprocess.Popen(reproductor + [str(ruta)], stdout=subprocess.DEVNULL,
                             stderr=subprocess.DEVNULL, **extra)
    except (OSError, RuntimeError):
        pass  # sin audio: la app sigue igual
