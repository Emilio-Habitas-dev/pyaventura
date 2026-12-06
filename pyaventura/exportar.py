"""Exporta el código de la Zona libre a un archivo .py que funcione fuera de la app
(por ejemplo en Visual Studio Code). Las librerías que no vienen con Python llevan
al lado del import un comentario con el comando para instalarlas."""
import ast
import sys

# Nombre con el que se importa -> nombre con el que se instala (cuando no coinciden).
NOMBRE_PIP = {"PIL": "pillow", "sklearn": "scikit-learn", "cv2": "opencv-python", "bs4": "beautifulsoup4",
              "yaml": "pyyaml", "dateutil": "python-dateutil", "skimage": "scikit-image"}


def _externa(modulo):
    """Nombre para pip si el módulo no viene con Python (o None)."""
    raiz = modulo.split(".")[0]
    if raiz in sys.stdlib_module_names or raiz == "__future__":
        return None
    return NOMBRE_PIP.get(raiz, raiz)


def preparar(codigo):
    """Devuelve el código listo para guardarlo como .py."""
    try:
        arbol = ast.parse(codigo)
    except SyntaxError:
        return codigo if codigo.endswith("\n") else codigo + "\n"   # se exporta tal cual
    lineas = codigo.split("\n")
    usa_turtle = False
    for nodo in ast.walk(arbol):
        if isinstance(nodo, ast.Import):
            modulos = [a.name for a in nodo.names]
        elif isinstance(nodo, ast.ImportFrom) and nodo.level == 0 and nodo.module:
            modulos = [nodo.module]
        else:
            continue
        usa_turtle |= any(m.split(".")[0] == "turtle" for m in modulos)
        paquetes = list(dict.fromkeys(p for p in map(_externa, modulos) if p))
        fin = nodo.end_lineno - 1
        if paquetes and "pip install" not in lineas[fin]:
            lineas[fin] += f"  # Si no la tienes, instálala en la terminal con: pip install {' '.join(paquetes)}"
    texto = "\n".join(lineas).rstrip() + "\n"
    if usa_turtle and not any(f in codigo for f in ("done()", "mainloop()", "exitonclick()")):
        # Fuera de la app, la ventana del dibujo se cerraría apenas termina el programa.
        texto += "\nimport turtle\nturtle.done()  # deja abierta la ventana del dibujo\n"
    return texto
