"""Íconos en pixel art dibujados con código (como los personajes).

Cada ícono es una lista de textos: cada carácter es un píxel y la paleta dice su
color («.» es transparente). Se convierten en tk.PhotoImage, que se puede poner en
cualquier etiqueta o botón, y se agrandan con zoom sin perder el estilo pixelado."""
import tkinter as tk

PALETA_GEMA = {
    "K": "#123A6B",   # contorno
    "W": "#F2FDFF",   # brillo
    "L": "#9BEBFF",   # cara clara
    "C": "#3FCDF2",   # cara media
    "c": "#1E95D2",   # cara en sombra
    "d": "#15609C",   # sombra profunda
}

# Dos cuadros: el brillo cambia de lugar y la gema «destella».
GEMA = [
    "...KKKKKK...",
    "..KWLCCCcK..",
    ".KWLLCCCccK.",
    "KLLLCCCCcccK",
    "KKKKKKKKKKKK",
    "KCLCCCCCccdK",
    ".KCCCCCCcdK.",
    "..KCCCCcdK..",
    "...KCCcdK...",
    "....KCdK....",
    ".....KK.....",
]
GEMA_BRILLO = [
    "...KKKKKK...",
    "..KLCCCWLK..",
    ".KLCCCWWLcK.",
    "KCCCCCCLLccK",
    "KKKKKKKKKKKK",
    "KCCCCCWCccdK",
    ".KCCCCWCcdK.",
    "..KCCCCcdK..",
    "...KCCcdK...",
    "....KCdK....",
    ".....KK.....",
]

_cache = {}


def imagen(pixeles, paleta, zoom=2, clave=None):
    """PhotoImage del ícono, agrandado `zoom` veces. Se guarda en caché (Tk necesita
    que la imagen siga existiendo mientras se muestra)."""
    clave = (clave or id(pixeles), zoom, id(tk._default_root))   # una por ventana principal
    if clave in _cache:
        return _cache[clave]
    alto, ancho = len(pixeles), len(pixeles[0])
    base = tk.PhotoImage(width=ancho, height=alto)
    for y, fila in enumerate(pixeles):
        for x, ch in enumerate(fila):
            if ch != ".":
                base.put(paleta[ch], (x, y))
    img = base.zoom(zoom, zoom) if zoom > 1 else base
    _cache[clave] = img
    return img


def gema(alto_px=22, brillo=False):
    """La gema de la tienda, con una altura aproximada de `alto_px` píxeles."""
    zoom = max(1, round(alto_px / len(GEMA)))
    pixeles = GEMA_BRILLO if brillo else GEMA
    return imagen(pixeles, PALETA_GEMA, zoom, clave=("gema", brillo))


def gema_animada(parent, alto_px=44, bg=None, ligero=False):
    """Etiqueta con la gema que destella cada tanto (salvo en modo ligero)."""
    lbl = tk.Label(parent, image=gema(alto_px), bd=0, bg=bg or parent.cget("bg"))
    if ligero:
        return lbl
    estado = {"brillo": False}

    def tic():
        if not lbl.winfo_exists():
            return
        estado["brillo"] = not estado["brillo"]
        lbl.configure(image=gema(alto_px, estado["brillo"]))
        lbl.after(180 if estado["brillo"] else 2200, tic)

    lbl.after(1200, tic)
    return lbl
