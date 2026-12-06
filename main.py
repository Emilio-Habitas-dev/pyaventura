"""PyAventura · Aprende Python jugando.

Ejecutar:  python3 main.py
Requisitos: Python 3.8+ con Tkinter (incluido en Python para Windows y macOS;
en Linux: sudo apt install python3-tk). No necesita instalar nada más.
"""
import sys

if sys.version_info < (3, 8):
    sys.exit("PyAventura necesita Python 3.8 o más reciente.")

try:
    import tkinter  # noqa: F401
except ImportError:
    sys.exit("Falta Tkinter. En Linux instálalo con:  sudo apt install python3-tk")

from pyaventura.ui.app import App


def _nitidez_windows():
    """En Windows, sin esto el sistema estira la ventana y las letras se ven
    borrosas; la app ya escala sola según la pantalla."""
    if sys.platform.startswith("win"):
        try:
            import ctypes
            ctypes.windll.shcore.SetProcessDpiAwareness(1)
        except (AttributeError, OSError):
            pass


def main():
    _nitidez_windows()
    App().mainloop()


if __name__ == "__main__":
    main()
