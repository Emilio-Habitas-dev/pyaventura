"""Personajes en pixel art (16 × 16) dibujados con código.

Cada personaje es una lista de 16 textos de 16 caracteres: cada carácter es un
píxel y la paleta dice de qué color es. «.» es transparente y «P» toma el color
del perfil (así cada estudiante tiene su versión). Se dibujan en un Canvas de
Tkinter juntando los píxeles iguales de cada fila en un solo rectángulo."""

BASE = {
    "K": "#1E1B2E",   # contorno
    "W": "#FFFFFF",
    "S": "#F5C6A0",   # piel
    "s": "#DFA57F",   # piel en sombra
    "H": "#6B3E26",   # pelo
    "M": "#C2185B",   # boca
    "B": "#3B5BA9",   # pantalón
    "R": "#E53935",
    "Y": "#FFD43B",
}

PERSONAJES = {
    "explorador": {"nombre": "Explorador", "paleta": {}, "pixeles": [
        "................",
        "....KKKKKK......",
        "...KPPPPPPK.....",
        "..KPPPPPPPPKKK..",
        "..KPPPPPPPPPPPK.",
        "..KKKKKKKKKKKK..",
        "..KHSSSSSSSSHK..",
        "..KSSKSSSSKSSK..",
        "..KSSKSSSSKSSK..",
        "..KsSSSSSSSSsK..",
        "...KSSSMMSSSK...",
        "....KKSSSSKK....",
        "...KPPPPPPPPK...",
        "..KSPPPPPPPPSK..",
        "...KBBBKKBBBK...",
        "...KKKK..KKKK...",
    ]},
    "robot": {"nombre": "Robot", "paleta": {"G": "#B8C1CC", "g": "#7A8594", "C": "#4FE3FF"}, "pixeles": [
        ".......KK.......",
        ".......RR.......",
        "........K.......",
        "...KKKKKKKKKK...",
        "...KGGGGGGGGK...",
        "...KGCCGGCCGK...",
        "...KGCCGGCCGK...",
        "...KGGGGGGGGK...",
        "...KGgKKKKgGK...",
        "...KKKKKKKKKK...",
        "....KggggggK....",
        "..KKPPPPPPPPKK..",
        "..KGKPPRRPPKGK..",
        "..KGKPPPPPPKGK..",
        "....KggKKggK....",
        "....KKK..KKK....",
    ]},
    "gato": {"nombre": "Gato", "paleta": {"O": "#F4A340", "o": "#D97E1F", "N": "#FF9EB5"}, "pixeles": [
        "................",
        "..KK........KK..",
        "..KOK......KOK..",
        "..KONKKKKKKNOK..",
        "..KOOOOOOOOOOK..",
        "..KOOOOOOOOOOK..",
        "..KOKKOOOOKKOK..",
        "..KOKWOOOOKWOK..",
        "..KOOOONNOOOOK..",
        "..KoOOKOOKOOoK..",
        "...KOOOOOOOOK...",
        "....KKKKKKKK....",
        "...KPPPPPPPPK.K.",
        "...KPPPPPPPPKOK.",
        "...KOOKKKKOOKK..",
        "...KKK....KKK...",
    ]},
    "astronauta": {"nombre": "Astronauta", "paleta": {"V": "#2D4A7A", "v": "#7FB2FF"}, "pixeles": [
        "....KKKKKKKK....",
        "...KWWWWWWWWK...",
        "..KWWKKKKKKWWK..",
        "..KWKVVVVvvKWK..",
        "..KWKVVVVVvKWK..",
        "..KWKVVVVVVKWK..",
        "..KWWKKKKKKWWK..",
        "...KWWWWWWWWK...",
        "....KKKKKKKK....",
        "..KKWWWWWWWWKK..",
        ".KWWWPPWWRRWWWK.",
        ".KWWWWWWWWWWWWK.",
        ".KKKWWWWWWWWKKK.",
        "...KWWWKKWWWK...",
        "...KPPPK.KPPPK..",
        "...KKKKK.KKKKK..",
    ]},
    "ninja": {"nombre": "Ninja", "paleta": {"N": "#2B2D42"}, "pixeles": [
        "................",
        "....KKKKKKKK....",
        "...KNNNNNNNNK...",
        "..KNNNNNNNNNNK..",
        "..KPPPPPPPPPPKPP",
        "..KNNNNNNNNNNK.P",
        "..KNSSSSSSSSNK..",
        "..KNSKSSSSKSNK..",
        "..KNNNNNNNNNNK..",
        "...KNNNNNNNNK...",
        "....KKKKKKKK....",
        "...KNNNPPNNNK...",
        "..KSNNNNNNNNSK..",
        "...KNNNKKNNNK...",
        "...KNNK..KNNK...",
        "...KKKK..KKKK...",
    ]},
    "mago": {"nombre": "Mago", "paleta": {}, "pixeles": [
        ".......KK.......",
        "......KPPK......",
        ".....KPPYPK.....",
        "....KPPPPPPK....",
        "...KPPPPPPPPK...",
        "..KKKKKKKKKKKK..",
        "...KSSSSSSSSK...",
        "...KSKSSSSKSK...",
        "...KSSSSSSSSK...",
        "...KWWWWWWWWK...",
        "....KWWWWWWK....",
        "...KPPKWWKPPK...",
        "..KPPPPKKPPPPK..",
        "..KPPPPYPPPPPK..",
        "..KPPPPPPPPPPK..",
        "...KKKKKKKKKK...",
    ]},
    "pirata": {"nombre": "Pirata", "paleta": {}, "pixeles": [
        "................",
        "....KKKKKKKK....",
        "...KRRRRRRRRK...",
        "..KRRWRRRRWRRKR.",
        "..KKKKKKKKKKKKRR",
        "..KSSSSSSSSSSK..",
        "..KSKKKSSSKSSK..",
        "..KSKKKSSSKSSK..",
        "..KSSSSSSSSSSK..",
        "..KSSSKMMKSSSK..",
        "...KSSSSSSSSK...",
        "....KKKKKKKK....",
        "...KWPWPWPWPK...",
        "..KSPWPWPWPWSK..",
        "...KBBBKKBBBK...",
        "...KKKK..KKKK...",
    ]},
    "dragon": {"nombre": "Dragón", "paleta": {"D": "#4CAF50", "d": "#2E7D32", "Y": "#FFE082"}, "pixeles": [
        "..W..........W..",
        "..WK........KW..",
        "...KKKKKKKKKK...",
        "..KDDDDDDDDDDK..",
        "..KDDKDDDDKDDK..",
        "..KDDWDDDDWDDK..",
        "..KDDDDDDDDDDK..",
        "..KDDDKDDKDDDK..",
        "..KdDDDDDDDDdK..",
        "...KDYYYYYYDK...",
        "....KKKKKKKK..K.",
        "..KKDYYYYYYDKKDK",
        "..KDDYYYYYYDDDK.",
        "...KDDDKKDDDK...",
        "...KddK..KddK...",
        "...KKKK..KKKK...",
    ]},
    "fantasma": {"nombre": "Fantasma", "paleta": {"b": "#FFB3C7"}, "pixeles": [
        "................",
        ".....KKKKKK.....",
        "....KWWWWWWK....",
        "...KWWWWWWWWK...",
        "..KWWWWWWWWWWK..",
        "..KWWKWWWWKWWK..",
        "..KWWKWWWWKWWK..",
        "..KWbWWWWWWbWK..",
        "..KWWWWKKWWWWK..",
        "..KWWWWWWWWWWK..",
        "..KWWWWWWWWWWK..",
        "..KWWWWWWWWWWK..",
        "..KWWWWWWWWWWK..",
        "..KWKWWKKWWKWK..",
        "..KK.KK..KK.KK..",
        "................",
    ]},
    "serpiente": {"nombre": "Serpiente Py", "paleta": {"B": "#3776AB", "Y": "#FFD43B"}, "pixeles": [
        "................",
        ".....KKKKKK.....",
        "....KBBBBBBK....",
        "...KBBWKBBBBK...",
        "...KBBBBBBBBK...",
        "...KBBBBBBRRK...",
        "....KBBBBKKK.R..",
        ".....KBBBK......",
        "....KBBBK.......",
        "...KBBBK..KKK...",
        "...KBBYKKKYYYK..",
        "...KYYYYYYYYYK..",
        "....KYYYYYYYK...",
        ".....KKKKKKK....",
        "................",
        "................",
    ]},
}

# El orden en que aparecen en la tienda (y su precio en gemas).
PRECIOS = {"explorador": 0, "gato": 40, "robot": 60, "ninja": 80, "pirata": 80, "fantasma": 100,
           "astronauta": 120, "mago": 150, "serpiente": 180, "dragon": 250}


def _oscurecer(color, t=0.3):
    c = color.lstrip("#")
    r, g, b = (int(c[i:i + 2], 16) for i in (0, 2, 4))
    return "#%02x%02x%02x" % (round(r * (1 - t)), round(g * (1 - t)), round(b * (1 - t)))


def dibujar(canvas, personaje, x, y, lado, color_perfil, etiqueta=None, espejo=False):
    """Dibuja el personaje en un cuadrado de `lado` píxeles con la esquina en (x, y).
    espejo=True lo dibuja mirando hacia el otro lado."""
    datos = PERSONAJES[personaje]
    paleta = dict(BASE, P=color_perfil, p=_oscurecer(color_perfil), **datos["paleta"])
    paso = lado / 16
    filas = [f[::-1] for f in datos["pixeles"]] if espejo else datos["pixeles"]
    for f, fila in enumerate(filas):
        c = 0
        while c < 16:
            ch = fila[c]
            fin = c
            while fin + 1 < 16 and fila[fin + 1] == ch:
                fin += 1
            if ch != ".":
                canvas.create_rectangle(x + c * paso, y + f * paso, x + (fin + 1) * paso, y + (f + 1) * paso,
                                        fill=paleta[ch], outline="", tags=etiqueta)
            c = fin + 1
