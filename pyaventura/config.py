"""Rutas, colores y constantes generales de PyAventura."""
import os
import sys
from pathlib import Path

APP_NOMBRE = "PyAventura"
VERSION = "1.03"

BASE = Path(__file__).resolve().parent.parent
ASSETS = BASE / "assets"
EJECUTABLE = getattr(sys, "frozen", False)   # versión empaquetada (Linux, Windows o macOS)


def _carpeta_datos() -> Path:
    """Usa ./datos junto a la app; si no se puede escribir (p. ej. PC escolar
    con permisos limitados) usa la carpeta personal del usuario."""
    opciones = [BASE / "datos", Path.home() / ".pyaventura"]
    if EJECUTABLE:
        # BASE es una carpeta temporal: los datos van junto al ejecutable (sirve
        # para llevarla en una USB). En macOS la app no puede escribir dentro de sí.
        junto = Path(sys.executable).resolve().parent / "datos"
        opciones = [Path.home() / ".pyaventura"] if sys.platform == "darwin" else [junto, Path.home() / ".pyaventura"]
    if os.environ.get("PYAVENTURA_DATOS"):  # p. ej. una carpeta de red del colegio
        opciones.insert(0, Path(os.environ["PYAVENTURA_DATOS"]))
    for carpeta in opciones:
        try:
            carpeta.mkdir(parents=True, exist_ok=True)
            prueba = carpeta / ".escritura"
            prueba.write_text("ok", encoding="utf-8")
            prueba.unlink()
            return carpeta
        except OSError:
            continue
    raise RuntimeError("No se encontró una carpeta donde guardar el progreso")


DATOS = _carpeta_datos()
PERFILES = DATOS / "perfiles"
CERTIFICADOS = DATOS / "certificados"
LIBRERIAS = DATOS / "librerias"   # NumPy y Pandas se instalan aquí (etapas 6 y 7)
PRACTICA = DATOS / "practica"     # la única carpeta donde los programas pueden crear y borrar archivos
PERFILES.mkdir(exist_ok=True)
CERTIFICADOS.mkdir(exist_ok=True)

# Paleta clara y alegre, con buen contraste para lectura.
C = {
    "fondo": "#F3F5FF",
    "tarjeta": "#FFFFFF",
    "borde": "#DDE1F2",
    "texto": "#1F2340",
    "suave": "#666C8F",
    "primario": "#5B5BD6",
    "primario_claro": "#E8E8FC",
    "exito": "#23A55A",
    "exito_claro": "#DDF6E7",
    "error": "#E5484D",
    "error_claro": "#FDE3E4",
    "naranja": "#FF8A1C",
    "amarillo": "#FFC93C",
    "bloqueado": "#C5C9DB",
    "codigo_fondo": "#1E1F33",
    "codigo_texto": "#F1F1F8",
    "calido_fondo": "#FFF1E6",     # error amable (naranja suave)
    "calido_texto": "#9A3412",
    "exito_texto": "#11683A",
    "entrada_fondo": "#FAFAFF",
    "editor_nums_fondo": "#17182A",
    "editor_nums": "#6C7091",
    "editor_sel": "#3E4170",
    "consola_fondo": "#101122",
    "consola_texto": "#E6E6F0",
}
PALETA_CLARA = dict(C)
PALETA_OSCURA = dict(C, **{
    "fondo": "#14152B", "tarjeta": "#1E2040", "borde": "#34375E", "texto": "#E8E9F7", "suave": "#A3A7CA",
    "primario": "#7B7BF0", "primario_claro": "#2C2E5E", "exito": "#2FB866", "exito_claro": "#173B2A",
    "error": "#FF6B70", "error_claro": "#3D1F25", "naranja": "#FF9A3C", "bloqueado": "#4A4D72",
    "calido_fondo": "#3A2618", "calido_texto": "#FFC59A", "exito_texto": "#8EE6B1", "entrada_fondo": "#262850",
})

# Sintaxis resaltada del editor (fondo oscuro).
SINTAXIS = {
    "clave": "#C792EA",
    "funcion": "#82AAFF",
    "texto": "#C3E88D",
    "numero": "#F78C6C",
    "comentario": "#7A7F9E",
}

SINTAXIS_BASE = dict(SINTAXIS)

# Temas del editor de código (se compran en la tienda).
TEMAS_EDITOR = {
    "noche": {},
    "oceano": {"codigo_fondo": "#0B2236", "codigo_texto": "#E3F2FD", "editor_nums_fondo": "#081A2A",
               "editor_sel": "#1E4B70", "consola_fondo": "#06121F",
               "sintaxis": {"clave": "#7FDBFF", "funcion": "#FFD166", "texto": "#9BE7A0", "numero": "#FF9F80",
                            "comentario": "#6E8BA3"}},
    "bosque": {"codigo_fondo": "#13261B", "codigo_texto": "#EAF7EC", "editor_nums_fondo": "#0E1D14",
               "editor_sel": "#2C5038", "consola_fondo": "#0A160F",
               "sintaxis": {"clave": "#F4C95D", "funcion": "#8FD3FE", "texto": "#B8F2A0", "numero": "#FFA577",
                            "comentario": "#6F8F79"}},
    "dulce": {"codigo_fondo": "#2B1631", "codigo_texto": "#FCEFFF", "editor_nums_fondo": "#221027",
              "editor_sel": "#5A2D66", "consola_fondo": "#1B0B20",
              "sintaxis": {"clave": "#FF8AD8", "funcion": "#9CC9FF", "texto": "#FFE58F", "numero": "#7CF0D4",
                           "comentario": "#9A7FA3"}},
    "contraste": {"codigo_fondo": "#000000", "codigo_texto": "#FFFFFF", "editor_nums_fondo": "#000000",
                  "editor_sel": "#444444", "consola_fondo": "#000000",
                  "sintaxis": {"clave": "#FFD700", "funcion": "#00E5FF", "texto": "#7CFF7C", "numero": "#FF8C69",
                               "comentario": "#B0B0B0"}},
}


def aplicar_paleta(oscuro=False, tema_editor="noche"):
    """Cambia los colores EN EL MISMO diccionario C (todas las pantallas lo comparten).
    Las pantallas que se creen después ya usan los colores nuevos."""
    C.update(PALETA_OSCURA if oscuro else PALETA_CLARA)
    tema = TEMAS_EDITOR.get(tema_editor, {})
    C.update({k: v for k, v in tema.items() if k != "sintaxis"})
    SINTAXIS.clear()
    SINTAXIS.update(SINTAXIS_BASE)
    SINTAXIS.update(tema.get("sintaxis", {}))


COLORES_AVATAR = ["#5B5BD6", "#23A55A", "#FF8A1C", "#E5484D", "#0EA5E9", "#D946EF"]

NOTA_APROBAR_PROYECTO = 0.70    # 70 % en el proyecto final de etapa = certificado
NOTA_SALTAR_ETAPA = 0.75        # 75 % en el examen de salto = etapa(s) superada(s)
SEGUNDOS_LECCION_RAPIDA = 180   # logro "Rayo veloz"
TIEMPO_MAX_PROGRAMA = 3.0       # segundos antes de cortar un programa
TIEMPO_MAX_DATOS = 20.0         # con numpy/pandas (cargarlos es lento en PCs modestas)
