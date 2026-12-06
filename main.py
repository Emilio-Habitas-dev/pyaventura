"""PyAventura · Aprende Python jugando.

Ejecutar:  python3 main.py
Requisitos: Python 3.8+ con Tkinter (incluido en Python para Windows y macOS;
en Linux: sudo apt install python3-tk). No necesita instalar nada más.
"""
import sys


def _como_python():
    """En el ejecutable (PyInstaller) no hay un «python» aparte: la app se llama a sí
    misma con «-I -c código …» para correr los programas de los estudiantes."""
    import traceback
    codigo = sys.argv[3]
    sys.argv = ["-c"] + sys.argv[4:]
    for nombre, fd, modo in (("stdin", 0, "r"), ("stdout", 1, "w"), ("stderr", 2, "w")):
        flujo = getattr(sys, nombre)
        try:
            if flujo is None:   # Windows y macOS sin consola
                setattr(sys, nombre, open(fd, modo, encoding="utf-8", errors="replace", closefd=False))
            else:
                flujo.reconfigure(encoding="utf-8", errors="replace")
        except (OSError, ValueError):
            pass
    try:
        exec(compile(codigo, "<string>", "exec"), {"__name__": "__main__"})
    except SystemExit:
        raise
    except BaseException:
        traceback.print_exc()
        sys.exit(1)
    sys.exit(0)


if getattr(sys, "frozen", False) and sys.argv[1:3] == ["-I", "-c"]:
    _como_python()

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
