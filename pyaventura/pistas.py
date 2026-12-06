"""Pistas por niveles para los ejercicios de programar.
Nivel 1: la idea (la pista escrita a mano o, si no hay, qué herramientas usar).
Nivel 2: la estructura de la solución, sin los detalles.
Nivel 3 (en la pantalla): la solución completa."""
import ast
import builtins
import re

_ESTRUCTURA = re.compile(r"^(def |class |for |while |if |elif |else\b|try\b|except\b|finally\b|with |import |from )")
_NO_MOSTRAR = {"print", "range", "str", "len", "list", "int"}


def _herramientas(solucion):
    """Funciones y métodos que usa la solución (sin repetir, en orden de aparición)."""
    try:
        arbol = ast.parse(solucion)
    except SyntaxError:
        return []
    nombres = []
    for nodo in ast.walk(arbol):
        if isinstance(nodo, ast.Call):
            f = nodo.func
            if isinstance(f, ast.Attribute):
                nombre = f".{f.attr}()"
            elif isinstance(f, ast.Name) and hasattr(builtins, f.id) and f.id not in _NO_MOSTRAR:
                nombre = f"{f.id}()"
            else:
                continue
            if nombre not in nombres:
                nombres.append(nombre)
    estructuras = []
    for palabra, texto in (("for ", "un bucle for"), ("while ", "un bucle while"), ("if ", "un if"),
                           ("def ", "una función (def)"), ("try", "try/except"), ("class ", "una clase")):
        if re.search(r"^\s*" + re.escape(palabra), solucion, re.M):
            estructuras.append(texto)
    return nombres[:8], estructuras


def idea(item):
    if item.get("pista"):
        return item["pista"]
    nombres, estructuras = _herramientas(item["solucion"])
    partes = []
    if estructuras:
        partes.append("Vas a necesitar " + _lista(estructuras) + ".")
    if nombres:
        partes.append("Te sirven: " + ", ".join(nombres) + ".")
    return " ".join(partes) or "Lee con calma el ejemplo del enunciado y escribe cada línea que debe aparecer."


def _lista(cosas):
    return cosas[0] if len(cosas) == 1 else ", ".join(cosas[:-1]) + " y " + cosas[-1]


def estructura(item):
    """La solución con las líneas de control y lo demás reemplazado por «# ...»."""
    inicial = item.get("inicial", "").strip("\n")
    solucion = item["solucion"]
    if inicial and solucion.startswith(inicial):
        resto = solucion[len(inicial):].strip("\n")
    else:
        inicial, resto = "", solucion
    lineas = []
    for linea in resto.split("\n"):
        if not linea.strip():
            if lineas and lineas[-1] != "":
                lineas.append("")
            continue
        sangria = linea[:len(linea) - len(linea.lstrip())]
        cuerpo = linea.strip()
        if _ESTRUCTURA.match(cuerpo):
            if cuerpo.startswith(("if ", "elif ", "while ")):
                cuerpo = cuerpo.split(" ", 1)[0] + " ...:"
            elif cuerpo.startswith("for ") and " in " in cuerpo:
                cuerpo = cuerpo.split(" in ", 1)[0] + " in ...:"
            lineas.append(sangria + cuerpo)
        elif cuerpo.startswith("return"):
            lineas.append(sangria + "return ...")
        elif not (lineas and lineas[-1] == sangria + "# ..."):
            lineas.append(sangria + "# ...")
    texto = "\n".join(lineas).strip("\n")
    controles = sum(1 for l in lineas if l.strip() not in ("", "# ...", "return ..."))
    if controles == 0:
        # Programa de pocas líneas sin bloques: se muestra cómo empieza.
        primera = _tapar(next((l for l in resto.split("\n") if l.strip()), ""))
        return "Así empieza:\n" + primera + ("\n# ..." if len(resto.strip().split("\n")) > 1 else "")
    return (inicial + "\n" if inicial else "") + texto


def _tapar(linea):
    """Reemplaza textos y números por ___ para mostrar la forma sin la respuesta."""
    linea = re.sub(r"""[fF]?("[^"]*"|'[^']*')""", "___", linea)
    return re.sub(r"\b\d+(\.\d+)?\b", "___", linea)
