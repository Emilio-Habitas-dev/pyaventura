"""Texto de explicación con el código resaltado.

Dentro de una explicación en español detecta lo que es código (print(), True, ==,
a[a > 5], las variables del ejemplo…) y lo muestra como un «chip» con el fondo y los
colores del editor. Como usa los colores del tema del editor, si el estudiante compra
otro tema en la tienda, las explicaciones también cambian de colores."""
import builtins
import io
import keyword
import re
import tkinter as tk
import tkinter.font as tkfont
import tokenize

from ..config import C, SINTAXIS
from .widgets import _PATRON, F, px

PALABRAS = ["True", "False", "None", "and", "or", "not", "if", "elif", "else", "for", "while", "def",
            "return", "import", "from", "in", "is", "break", "continue", "class", "try", "except",
            "finally", "lambda", "with", "yield", "pass", "global", "self", "__init__", "__str__",
            "int", "float", "str", "bool", "list", "dict", "tuple"]
_OPS_LARGOS = r"==|!=|>=|<=|\*\*|//|\+=|-=|\*=|/=|->"
_OPS = _OPS_LARGOS + r"|[<>=+*/%&|]"
_CADENA = r'"[^"\n]{0,40}"|\'[^\'\n]{0,40}\''
_ARGS = r"\((?:[^()]|\([^()]*\))*\)"               # paréntesis con un nivel de anidación
_INDICE = r"\[(?:[^\[\]]|\[[^\[\]]*\])*\]"
_NUMERO = r"\b\d+(?:\.\d+)?\b"
_PALABRAS_ES = "del|el|la|los|las|un|una|de|que|en|con|por|es|se|lo|al|signo|operador|símbolo"


def _variables(codigo):
    """Nombres que usa el código de ejemplo (sin funciones ni palabras de Python)."""
    if not codigo:
        return set()
    nombres, anterior = set(), None
    try:
        for tok in tokenize.generate_tokens(io.StringIO(codigo).readline):
            if tok.type == tokenize.NAME and not keyword.iskeyword(tok.string) \
                    and not hasattr(builtins, tok.string) and anterior != "." \
                    and tok.string not in ("a", "e", "o", "u", "y"):   # en español son palabras
                nombres.add(tok.string)
            if tok.type not in (tokenize.NL, tokenize.NEWLINE, tokenize.COMMENT):
                anterior = tok.string
    except (tokenize.TokenError, IndentationError, SyntaxError):
        pass
    return nombres


def _patron(variables):
    vars_ = "|".join(re.escape(v) for v in sorted(variables, key=len, reverse=True))
    nombre = r"[A-Za-z_]\w*"
    cadena_llamadas = (rf"(?:{nombre}|{_CADENA})(?:\.{nombre}|{_ARGS}|{_INDICE})+"   # print(...), df["x"], "-".join(l)
                       rf"|\.{nombre}{_ARGS}"                                       # .upper()
                       rf"|\((?:[^()])*\)\.{nombre}{_ARGS}")                        # (a > 5).sum()
    operando = (rf"(?:{cadena_llamadas}|{_CADENA}|{_NUMERO}|\b(?:True|False|None)\b"
                + (rf"|\b(?:{vars_})\b" if vars_ else "")
                + rf"|\b[a-zA-Z]\b(?=\s*(?:{_OPS})|\s*$)|(?<=[\s(])[a-zA-Z]\b|\b{nombre}_\w*)")
    expresion = rf"{operando}(?:[ \t]*(?:{_OPS})[ \t]*{operando})+"
    amplio = rf"(?:{operando}|{nombre})"
    asignacion = rf"\b(?!(?:{_PALABRAS_ES})\b){nombre}[ \t]*(?:\+=|-=|\*=|=(?!=))[ \t]*{amplio}(?:[ \t]*(?:{_OPS})[ \t]*{amplio})*"
    bucle = rf"\bfor[ \t]+{nombre}[ \t]+in[ \t]+(?:{cadena_llamadas}|{nombre})"
    importar = rf"\b(?:from[ \t]+{nombre}[ \t]+)?import[ \t]+{nombre}(?:[ \t]+as[ \t]+{nombre})?"
    partes = [bucle, importar, asignacion, expresion, cadena_llamadas, _CADENA,
              rf"(?:(?<=\s)|^)(?:{_OPS_LARGOS})(?=\s|$)",            # == suelto (en listas de operadores)
              rf"(?:(?<=\s)|^)[<>=*/%](?=\s|$)",                     # > suelto
              rf"\b(?:{'|'.join(PALABRAS)})\b"]
    # Variables del ejemplo sueltas: solo las de una letra o con _ / dígitos (las demás
    # suelen ser palabras del español, como «texto» o «lista», y se marcan solo dentro de código).
    sueltas = "|".join(re.escape(v) for v in variables if len(v) == 1 or re.search(r"[_\d]", v))
    if sueltas:
        partes.append(rf"\b(?:{sueltas})\b")
    return re.compile("|".join(f"(?:{p})" for p in partes), re.M)


def segmentos(texto, codigo=None):
    """[(texto, es_codigo)] para una explicación."""
    patron = _patron(_variables(codigo))
    res, pos = [], 0
    for m in patron.finditer(texto):
        if not m.group().strip():
            continue
        if m.start() > pos:
            res.append((texto[pos:m.start()], False))
        res.append((m.group(), True))
        pos = m.end()
    if pos < len(texto):
        res.append((texto[pos:], False))
    return res


_MONOS = {}


def _fuente_mono(fuente):
    """Fuente de código del mismo tamaño (y peso) que el texto que la rodea."""
    clave = (fuente.cget("size"), fuente.cget("weight"))
    if clave not in _MONOS or not _MONOS[clave].actual():
        _MONOS[clave] = tkfont.Font(family=F["_mono"], size=clave[0], weight=clave[1])
    return _MONOS[clave]


class TextoCodigo(tk.Text):
    """Etiqueta de varias líneas con los fragmentos de código resaltados."""

    def __init__(self, parent, texto, codigo=None, fuente="normal", fg=None, bg=None, ancho_px=700):
        bg = bg or parent.cget("bg")
        fuente_f = F[fuente]
        caracteres = max(20, int(px(ancho_px) / max(1, fuente_f.measure("n"))))
        super().__init__(parent, wrap="word", font=fuente_f, bg=bg, fg=fg or C["texto"], bd=0,
                         highlightthickness=0, padx=0, pady=0, width=caracteres, height=1,
                         cursor="arrow", spacing1=px(2), spacing3=px(2), takefocus=0)
        self.tag_configure("chip", background=C["codigo_fondo"], foreground=C["codigo_texto"],
                           font=_fuente_mono(fuente_f))
        for tag, color in SINTAXIS.items():
            self.tag_configure("s_" + tag, foreground=color)
        for trozo, es_codigo in segmentos(texto, codigo):
            if not es_codigo:
                self.insert("end", trozo)
                continue
            inicio = self.index("end-1c")
            relleno = "\u00a0" if len(trozo) == 1 and trozo in "<>=*/%" else ""   # operadores alineados
            # Espacios que no cortan la línea: el chip nunca se parte en dos renglones.
            chip = "\u00a0" + trozo.replace(" ", "\u00a0") + relleno + "\u00a0"
            self.insert("end", chip, "chip")
            for m in _PATRON.finditer(trozo):
                self.tag_add("s_" + m.lastgroup, f"{inicio}+{m.start() + 1}c", f"{inicio}+{m.end() + 1}c")
        for tag in SINTAXIS:
            self.tag_raise("s_" + tag, "chip")
        self.configure(state="disabled")
        self._lineas = texto.count("\n") + 1 + len(texto) // max(1, caracteres)
        self.configure(height=self._lineas)
        self.bind("<Configure>", self._ajustar)

    def _ajustar(self, _e=None):
        try:
            n = self.count("1.0", "end-1c", "displaylines")
            n = (n[0] if isinstance(n, tuple) else n) or 0
        except tk.TclError:
            return
        n = max(1, int(n) + (0 if self.get("end-2c") == "\n" else 1))
        if n != int(self.cget("height")):
            self.configure(height=n)
