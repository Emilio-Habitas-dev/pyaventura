"""Dibujo con código: una versión propia del módulo turtle.
El programa del estudiante corre en un proceso aparte con un módulo «turtle»
falso que no abre ventanas: solo anota los trazos. La app después los dibuja
en un Canvas (con animación) y puede comparar dos dibujos."""
import json
import math

from .ejecutor import ejecutar

_ENVOLTORIO_DIBUJO = r'''
import sys, builtins, json, math, traceback, types

ops = []
estado = {"bg": "white"}

class _Exceso(Exception):
    pass

def _color(c):
    if isinstance(c, (tuple, list)) and len(c) == 3:
        if all(isinstance(x, float) and x <= 1 for x in c):
            c = [int(x * 255) for x in c]
        return "#%02x%02x%02x" % tuple(max(0, min(255, int(x))) for x in c)
    return str(c)

class Turtle:
    def __init__(self, *a, **k):
        self._x = self._y = 0.0
        self._h = 0.0
        self._pluma = True
        self._color = "black"
        self._relleno = "black"
        self._grosor = 1
        self._puntos = None
        self._visible = True
        _tortugas.append(self)

    def _ir(self, x, y):
        if self._pluma:
            ops.append(["s", round(self._x, 2), round(self._y, 2), round(x, 2), round(y, 2), self._color, self._grosor])
            if len(ops) > 60000:
                raise _Exceso("demasiados trazos")
        if self._puntos is not None:
            self._puntos.append([round(x, 2), round(y, 2)])
        self._x, self._y = float(x), float(y)

    def forward(self, d):
        r = math.radians(self._h)
        self._ir(self._x + d * math.cos(r), self._y + d * math.sin(r))
    fd = forward
    def backward(self, d):
        self.forward(-d)
    bk = back = backward
    def left(self, a):
        self._h = (self._h + a) % 360
    lt = left
    def right(self, a):
        self.left(-a)
    rt = right
    def goto(self, x, y=None):
        if y is None:
            x, y = x
        self._ir(x, y)
    setpos = setposition = goto
    def setx(self, x):
        self._ir(x, self._y)
    def sety(self, y):
        self._ir(self._x, y)
    def setheading(self, a):
        self._h = a % 360
    seth = setheading
    def home(self):
        self._ir(0, 0)
        self._h = 0
    def penup(self):
        self._pluma = False
    pu = up = penup
    def pendown(self):
        self._pluma = True
    pd = down = pendown
    def isdown(self):
        return self._pluma
    def pensize(self, w=None):
        if w is None:
            return self._grosor
        self._grosor = w
    width = pensize
    def color(self, *c):
        if not c:
            return (self._color, self._relleno)
        if len(c) == 3 and all(isinstance(x, (int, float)) for x in c):
            c = (c,)
        self._color = _color(c[0])
        self._relleno = _color(c[1] if len(c) > 1 else c[0])
    def pencolor(self, *c):
        if not c:
            return self._color
        self._color = _color(c[0] if len(c) == 1 else c)
    def fillcolor(self, *c):
        if not c:
            return self._relleno
        self._relleno = _color(c[0] if len(c) == 1 else c)
    def begin_fill(self):
        self._puntos = [[round(self._x, 2), round(self._y, 2)]]
    def end_fill(self):
        if self._puntos and len(self._puntos) > 2:
            ops.append(["p", self._puntos, self._relleno])
        self._puntos = None
    def circle(self, radio, extent=None, steps=None):
        extent = 360 if extent is None else extent
        frac = abs(extent) / 360
        if steps is None:
            steps = 1 + int(min(11 + abs(radio) / 6.0, 59.0) * frac)
        w = extent / steps
        w2 = 0.5 * w
        l = 2.0 * radio * math.sin(math.radians(w2))
        if radio < 0:
            l, w, w2 = -l, -w, -w2
        self.left(w2)
        for _ in range(steps):
            self.forward(l)
            self.left(w)
        self.left(-w2)
    def dot(self, size=None, *c):
        color = _color(c[0] if len(c) == 1 else c) if c else self._color
        ops.append(["d", round(self._x, 2), round(self._y, 2), size or max(self._grosor + 4, 2 * self._grosor), color])
    def write(self, texto, *a, **k):
        ops.append(["t", round(self._x, 2), round(self._y, 2), str(texto), self._color])
    def position(self):
        return (round(self._x, 2), round(self._y, 2))
    pos = position
    def xcor(self):
        return round(self._x, 2)
    def ycor(self):
        return round(self._y, 2)
    def heading(self):
        return self._h
    def distance(self, x, y=None):
        if y is None:
            x, y = x
        return math.hypot(x - self._x, y - self._y)
    def hideturtle(self):
        self._visible = False
    ht = hideturtle
    def showturtle(self):
        self._visible = True
    st = showturtle
    def _nada(self, *a, **k):
        return None
    speed = shape = shapesize = stamp = clear = reset = _nada

class _Pantalla:
    def bgcolor(self, *c):
        if c:
            estado["bg"] = _color(c[0] if len(c) == 1 else c)
        return estado["bg"]
    def _nada(self, *a, **k):
        return None
    setup = title = tracer = update = exitonclick = mainloop = listen = onkey = onclick = delay = _nada

_tortugas = []
_pantalla = _Pantalla()
modulo = types.ModuleType("turtle")
modulo.Turtle = modulo.Pen = modulo.RawTurtle = Turtle
modulo.Screen = lambda *a, **k: _pantalla
_principal = []

def _tortuga():
    if not _principal:
        _principal.append(Turtle())
    return _principal[0]

for _nombre in [n for n in dir(Turtle) if not n.startswith("_")]:
    setattr(modulo, _nombre, (lambda n: lambda *a, **k: getattr(_tortuga(), n)(*a, **k))(_nombre))
modulo.bgcolor = _pantalla.bgcolor
for _nombre in ("done", "mainloop", "exitonclick", "tracer", "update", "setup", "title"):
    setattr(modulo, _nombre, lambda *a, **k: None)
sys.modules["turtle"] = modulo

def _input(mensaje=""):
    linea = sys.stdin.readline()
    if not linea:
        raise EOFError("no hay más datos de entrada")
    return linea.rstrip("\r\n")

builtins.input = _input
_codigo = sys.argv[1]
error = None
try:
    exec(compile(_codigo, "<tu_codigo>", "exec"), {"__name__": "__main__"})
except SystemExit:
    pass
except BaseException as e:
    linea = e.lineno if isinstance(e, SyntaxError) else None
    if linea is None:
        for f in traceback.extract_tb(e.__traceback__):
            if f.filename == "<tu_codigo>":
                linea = f.lineno
    detalle = e.msg if isinstance(e, SyntaxError) else e
    error = ("Demasiados trazos" if isinstance(e, _Exceso) else type(e).__name__, linea or "", str(detalle))
final = [[t._x, t._y, t._h] for t in _tortugas if t._visible]
sys.stderr.write("@@DATOS@@" + json.dumps({"ops": ops, "bg": estado["bg"], "tortugas": final}) + "@@FIN@@")
if error:
    sys.stderr.write("@@ERROR@@%s|%s|%s" % error)
'''


def dibujar(codigo, entrada=""):
    """Ejecuta un programa de dibujo. Devuelve (Resultado, dibujo)."""
    res = ejecutar(codigo, entrada, envoltorio=_ENVOLTORIO_DIBUJO, extra_tiempo=2)
    try:
        dibujo = json.loads(res.datos) if res.datos else None
    except ValueError:
        dibujo = None
    return res, dibujo or {"ops": [], "bg": "white", "tortugas": []}


# ── Comparar dibujos ─────────────────────────────────────────────────────
CELDA = 4  # tamaño (en pasos de tortuga) de cada «pixel» al comparar


def _celdas(dibujo):
    """Rasteriza los trazos en una grilla gruesa: así dos dibujos con la misma
    forma coinciden aunque se hayan hecho con órdenes distintas."""
    puntos = set()
    for op in dibujo["ops"]:
        if op[0] != "s":
            continue
        x1, y1, x2, y2 = op[1:5]
        n = max(1, int(math.hypot(x2 - x1, y2 - y1)))
        for k in range(n + 1):
            t = k / n
            puntos.add((round((x1 + (x2 - x1) * t) / CELDA), round((y1 + (y2 - y1) * t) / CELDA)))
    return puntos


def similitud(a, b):
    """0 a 1: cuánto se parecen las formas de dos dibujos (sin mirar colores)."""
    ca, cb = _celdas(a), _celdas(b)
    if not ca or not cb:
        return 0.0
    # Se perdona una celda de diferencia (redondeos, grosor).
    def cerca(c, otro):
        x, y = c
        return any((x + dx, y + dy) in otro for dx in (-1, 0, 1) for dy in (-1, 0, 1))
    cubre_a = sum(1 for c in ca if cerca(c, cb)) / len(ca)
    cubre_b = sum(1 for c in cb if cerca(c, ca)) / len(cb)
    return min(cubre_a, cubre_b)


PARECIDO_MINIMO = 0.92
