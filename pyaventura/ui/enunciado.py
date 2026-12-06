"""Enunciado ordenado del desafío del día: Problema · Indicaciones · Salida esperada.

Todo se arma a partir de los datos del ejercicio (enunciado y pruebas verificadas),
así los ejemplos de la «terminal» siempre son correctos."""
import io
import re
import tkinter as tk
import tokenize

from ..config import C
from .texto_rico import TextoCodigo
from .widgets import F, etiqueta, px

_PALABRAS_COMUNES = {"print", "input", "int", "float", "str", "range", "len", "i", "n", "x", "t", "c",
                     "if", "else", "for", "in", "while", "def", "return", "import", "from", "True", "False"}


_EJEMPLO_LINEA = re.compile(r"^\s*(Ejemplo|Por ejemplo|\(para|\(con|Para \d|Debe aparecer)", re.I)


def problema(item):
    """El enunciado sin los ejemplos (que ahora se ven en la terminal de «Salida esperada»)."""
    salidas = {l.strip() for p in item["pruebas"] for l in p["salida"].split("\n") if l.strip()}
    parrafos = []
    for par in item["enunciado"].split("\n\n"):
        lineas = [l for l in par.split("\n") if l.strip()]
        utiles = [l.strip() for l in lineas
                  if l.strip() not in ("...", "…") and not _EJEMPLO_LINEA.match(l)]
        es_ejemplo = (not utiles or all(l in salidas for l in utiles)
                      or any(l == "→" or l.endswith(" →") for l in utiles)
                      or re.fullmatch(r"\(.*\)\.?", " ".join(utiles), re.S))     # «(60 → 58 mejoró, …)»
        if es_ejemplo:
            if parrafos and parrafos[-1].endswith(":"):
                parrafos[-1] = parrafos[-1][:-1] + "."   # el «:» anunciaba el ejemplo quitado
            continue                                   # es un ejemplo: ya está en la terminal
        lineas = [l for l in lineas if not _EJEMPLO_LINEA.match(l) and "debe aparecer" not in l]
        texto = re.sub(r"^\([^)]*\)\.?\s*", "", "\n".join(lineas))   # «(salida 13, duración 125). …»
        # «… Para 3:» o «Ejemplo: 3 y 4 → 7» al final de una oración.
        texto = re.sub(r"\s*(Para \d[^.\n]*|Ejemplo[^\n]*|Por ejemplo[^\n]*)$", "", texto)
        texto = re.sub(r"\s+así\s*:?\s*$", "", texto)
        texto = texto.strip()
        if texto:
            parrafos.append(texto)
    texto = "\n\n".join(parrafos)
    texto = re.sub(r":\s*$", ".", texto)
    if texto and texto[-1] not in ".!?»)":
        texto += "."
    return texto


def _numerica(linea):
    return bool(re.fullmatch(r"\s*-?\d+(\.\d+)?(\s+-?\d+(\.\d+)?)*\s*", linea))


def indicaciones(item):
    """Lista de indicaciones cortas sobre cómo leer los datos y cómo mostrar el resultado."""
    pruebas = item["pruebas"]
    entradas = [p["entrada"].split("\n") if p["entrada"] else [] for p in pruebas]
    cantidades = {len(e) for e in entradas}
    todas = [l for e in entradas for l in e]
    ind = []
    if not todas:
        ind.append("No pide datos: el programa solo muestra el resultado.")
    else:
        if len(cantidades) == 1:
            n = cantidades.pop()
            ind.append("Lee 1 dato con input()." if n == 1 else
                       f"Lee {n} datos con input(), uno por línea, en el orden del ejemplo.")
        else:
            ind.append("Lee los datos con input(), uno por línea, en el orden del ejemplo "
                       "(la cantidad cambia según la prueba).")
        if any(len(l.split()) > 1 for l in todas):
            ind.append("Algunos datos vienen en UNA sola línea separados por espacios: usa input().split().")
        if todas and all(_numerica(l) for l in todas):
            decimales = any("." in l for l in todas)
            ind.append(f"Son números: conviértelos con {'float(...)' if decimales else 'int(...)'} antes de calcular.")
    for req in item.get("requiere", []):
        opciones = " o ".join(req.split("|"))
        ind.append(f"Tienes que usar: {opciones}.")
    if item.get("inicial", "").strip():
        ind.append("El editor ya trae un poco de código para empezar.")
    lineas_salida = max(len(p["salida"].split("\n")) for p in pruebas)
    ind.append("Muestra el resultado EXACTAMENTE como en la salida esperada"
               + (", una cosa por línea." if lineas_salida > 1 else "."))
    if len(pruebas) > 1:
        ind.append(f"Al pulsar Comprobar, la app prueba tu programa con {len(pruebas)} entradas distintas.")
    return ind


def terminal(parent, pruebas, maximo=2):
    """Caja tipo terminal con ejemplos: lo que escribe la persona y lo que muestra el programa."""
    t = tk.Text(parent, bg=C["consola_fondo"], fg=C["consola_texto"], font=F["mono_peque"], bd=0,
                highlightthickness=0, padx=px(14), pady=px(10), wrap="none", cursor="arrow", height=1)
    t.tag_configure("rotulo", foreground="#8A90B5")
    t.tag_configure("entrada", foreground="#FFD166")
    t.tag_configure("salida", foreground="#E6E6F0")
    for k, prueba in enumerate(pruebas[:maximo]):
        if k:
            t.insert("end", "\n")
        t.insert("end", f"# Ejemplo {k + 1}\n", "rotulo")
        for linea in (prueba["entrada"].split("\n") if prueba["entrada"] else []):
            t.insert("end", "> " + linea + "\n", "entrada")
        t.insert("end", prueba["salida"] + "\n", "salida")
    lineas = int(t.index("end-1c").split(".")[0])
    t.configure(height=min(22, lineas), state="disabled")
    return t


def leyenda(parent, con_entrada=True):
    fila = tk.Frame(parent, bg=parent.cget("bg"))
    if con_entrada:
        tk.Label(fila, text="> dato", font=F["mono_peque"], fg="#FFD166", bg=C["consola_fondo"],
                 padx=px(6)).pack(side="left")
        etiqueta(fila, " lo escribe la persona (input)   ", "peque", fg=C["suave"]).pack(side="left")
    tk.Label(fila, text="resultado", font=F["mono_peque"], fg="#E6E6F0", bg=C["consola_fondo"],
             padx=px(6)).pack(side="left")
    etiqueta(fila, " lo muestra tu programa (print)", "peque", fg=C["suave"]).pack(side="left")
    return fila


def _palabras(codigo):
    """Nombres y operadores «interesantes» de un código (para buscar lecciones parecidas)."""
    r = set()
    try:
        for tok in tokenize.generate_tokens(io.StringIO(codigo).readline):
            if tok.type == tokenize.NAME and tok.string not in _PALABRAS_COMUNES:
                r.add(tok.string)
            elif tok.type == tokenize.OP and tok.string in ("//", "%", "**", "[", "{", "+=", ".", "=="):
                r.add(tok.string)
    except (tokenize.TokenError, IndentationError, SyntaxError):
        pass
    return r


def relacionadas(desafio, secciones, cuantas=4):
    """Las lecciones más parecidas al desafío (por el código que usan), buscando en su
    sección y en las anteriores. Devuelve [(sección, índice sección, índice lección, lección)]."""
    buscadas = _palabras(desafio["solucion"])
    lecciones = [(i_sec, i_lec, sec, lec) for i_sec, sec in enumerate(secciones[:desafio["etapa"]])
                 for i_lec, lec in enumerate(sec["lecciones"])]
    palabras = {lec["id"]: _palabras("\n".join(p.get("codigo") or p.get("solucion") or "" for p in lec["pasos"]))
                for _, _, _, lec in lecciones}
    # Una palabra que aparece en pocas lecciones (como .get) pesa más que una que está en todas.
    veces = {}
    for conj in palabras.values():
        for w in conj:
            veces[w] = veces.get(w, 0) + 1
    candidatas = []
    for i_sec, i_lec, seccion, lec in lecciones:
        puntaje = sum(1 / veces[w] for w in buscadas & palabras[lec["id"]])
        if puntaje:
            puntaje += 0.3 if i_sec == desafio["etapa"] - 1 else 0
        candidatas.append((puntaje, i_sec, i_lec, seccion, lec))
    candidatas.sort(key=lambda x: (-x[0], -x[1], x[2]))
    return [(sec, i_sec, i_lec, lec) for puntaje, i_sec, i_lec, sec, lec in candidatas[:cuantas] if puntaje > 0]


def problema_widget(parent, item, ancho):
    return TextoCodigo(parent, problema(item), codigo=item.get("inicial"), ancho_px=ancho)
