"""Animación de la racha a partir de un spritesheet (PNG).

Configuración en assets/racha/racha.json; ver assets/racha/LEEME.txt.
Los cuadros se recortan una sola vez y se guardan en caché, y la animación usa
un único temporizador `after`, así que casi no consume CPU. En «modo ligero»
se muestra un cuadro fijo.
"""
import json
import math
from fractions import Fraction
import tkinter as tk

from .config import ASSETS

CARPETA = ASSETS / "racha"
_CONFIG_DEFECTO = {
    "archivo": "racha_spritesheet.png",
    "ancho_cuadro": 32, "alto_cuadro": 32,
    "escala": 2,
    "animaciones": {
        "activa": {"fila": 0, "columna_inicial": 0, "cuadros": 8, "fps": 10},
        "apagada": {"fila": 1, "columna_inicial": 0, "cuadros": 8, "fps": 4},
    },
}
_cache = {}


def cargar_config():
    try:
        datos = json.loads((CARPETA / "racha.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return dict(_CONFIG_DEFECTO)
    cfg = dict(_CONFIG_DEFECTO)
    cfg.update({k: v for k, v in datos.items() if not k.startswith("_")})
    return cfg


# ── Llama de reemplazo en pixel art (también genera el PNG de ejemplo) ───
def pixeles_llama(cuadro, total=8, apagada=False, tam=32):
    """Matriz tam×tam de colores '#rrggbb' (o None = transparente)."""
    fase = 2 * math.pi * cuadro / total
    if apagada:
        capas = ["#8A8FA8", "#A9AEC4", "#C9CDDD", "#E4E6EF"]
        borde = "#5D6178"
        alto, vaiven = 18 + 1.0 * math.sin(fase), 0.8
    else:
        capas = ["#F0502E", "#FF8A1C", "#FFC93C", "#FFF3B0"]
        borde = "#7A2A12"
        alto, vaiven = 25 + 2.0 * math.sin(fase), 2.2
    radio = tam * 0.34
    abajo = tam - 3

    def ancho(t, r):
        if t < 0 or t > 1:
            return -1
        if t < 0.35:
            return r * math.sqrt(max(0.0, 1 - ((0.35 - t) / 0.35) ** 2))
        return r * (1 - (t - 0.35) / 0.65) ** 1.4

    m = [[None] * tam for _ in range(tam)]
    for y in range(tam):
        for x in range(tam):
            for nivel in range(3, -1, -1):  # de adentro hacia afuera
                escala = [1.0, 0.72, 0.48, 0.26][nivel]
                h = alto * [1.0, 0.82, 0.62, 0.40][nivel]
                t = (abajo - y) / h
                cx = tam / 2 + vaiven * t * t * math.sin(fase + nivel * 0.7)
                if abs(x + 0.5 - cx) <= ancho(t, radio * escala):
                    m[y][x] = capas[nivel]
                    break
    # contorno de 1 pixel
    contorno = []
    for y in range(tam):
        for x in range(tam):
            if m[y][x] is None and any(
                    0 <= y + dy < tam and 0 <= x + dx < tam and m[y + dy][x + dx] not in (None, borde)
                    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                contorno.append((x, y))
    for x, y in contorno:
        m[y][x] = borde
    return m


def _redimensionar(img, factor):
    """Escala por un factor cualquiera (p. ej. 2.7 ≈ 8/3) con zoom+subsample,
    sin suavizar: ideal para pixel art."""
    fr = Fraction(factor).limit_denominator(4)
    if fr.numerator > 1:
        img = img.zoom(fr.numerator)
    if fr.denominator > 1:
        img = img.subsample(fr.denominator)
    return img


def _cuadros_reemplazo(master, estado, escala, fondo):
    total = 8
    cuadros = []
    for i in range(total):
        m = pixeles_llama(i, total, apagada=(estado != "activa"))
        img = tk.PhotoImage(master=master, width=32, height=32)
        filas = " ".join("{" + " ".join(c or fondo for c in fila) + "}" for fila in m)
        img.put(filas)
        cuadros.append(_redimensionar(img, escala))
    return cuadros, 10 if estado == "activa" else 4


def cuadros(master, estado, multiplicador=1, fondo="#FFFFFF"):
    """Devuelve (lista de PhotoImage, fps) para el estado pedido."""
    clave = (estado, multiplicador, fondo)
    if clave in _cache:
        return _cache[clave]
    cfg = cargar_config()
    reduccion = max(1, int(cfg.get("reduccion", 1)))
    escala = max(0.25, float(cfg.get("escala", 1)) * multiplicador / reduccion)
    try:
        hoja = tk.PhotoImage(master=master, file=str(CARPETA / cfg["archivo"]))
        anim = cfg["animaciones"].get(estado) or cfg["animaciones"]["activa"]
        w, h = int(cfg["ancho_cuadro"]), int(cfg["alto_cuadro"])
        fila = int(anim.get("fila", 0))
        col0 = int(anim.get("columna_inicial", 0))
        n = int(anim.get("cuadros") or (hoja.width() // w - col0))
        lista = []
        for i in range(n):
            x, y = (col0 + i) * w, fila * h
            if x + w > hoja.width() or y + h > hoja.height():
                break
            img = tk.PhotoImage(master=master, width=w, height=h)
            img.tk.call(img, "copy", hoja, "-from", x, y, x + w, y + h, "-to", 0, 0)
            img = _redimensionar(img, escala)
            lista.append(img)
        if not lista:
            raise ValueError("spritesheet sin cuadros")
        resultado = (lista, max(1, float(anim.get("fps", 8))))
    except (tk.TclError, OSError, KeyError, ValueError):
        resultado = _cuadros_reemplazo(master, estado, escala, fondo)
    _cache[clave] = resultado
    return resultado


class SpriteRacha(tk.Label):
    """Etiqueta animada con la llama de la racha."""

    def __init__(self, parent, estado="activa", multiplicador=1, ligero=False, bg="#FFFFFF"):
        super().__init__(parent, bg=bg, bd=0)
        from .ui import widgets  # escala según el tamaño de la pantalla
        multiplicador = round(multiplicador * widgets.ESCALA, 2)
        self._cuadros, fps = cuadros(self, estado, multiplicador, bg)
        self._espera = int(1000 / fps)
        self._i = 0
        self._tarea = None
        self.configure(image=self._cuadros[0])
        if not ligero and len(self._cuadros) > 1:
            self._tarea = self.after(self._espera, self._avanzar)

    def _avanzar(self):
        self._i = (self._i + 1) % len(self._cuadros)
        self.configure(image=self._cuadros[self._i])
        self._tarea = self.after(self._espera, self._avanzar)

    def destroy(self):
        if self._tarea:
            self.after_cancel(self._tarea)
            self._tarea = None
        super().destroy()
