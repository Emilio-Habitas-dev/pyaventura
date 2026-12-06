"""Tienda de recompensas: se compra con gemas (1 gema por cada 10 XP ganados).
Lo comprado es solo visual: colores de avatar, marcos, títulos y temas del editor."""
from . import progreso
from .personajes import PERSONAJES, PRECIOS

ARCOIRIS = ["#E5484D", "#FF8A1C", "#FFC93C", "#23A55A", "#0EA5E9", "#7B61FF"]

CATALOGO = [
    # (id, categoría, nombre, precio, valor)
    *[("pj_" + k, "personaje", PERSONAJES[k]["nombre"], precio, k) for k, precio in PRECIOS.items()],
    ("color_oro", "color", "Dorado", 20, "#D4A017"),
    ("color_esmeralda", "color", "Esmeralda", 20, "#0F9D74"),
    ("color_rubi", "color", "Rubí", 20, "#C2185B"),
    ("color_cielo", "color", "Cielo", 20, "#0284C7"),
    ("color_lavanda", "color", "Lavanda", 20, "#9B7BF0"),
    ("color_grafito", "color", "Grafito", 20, "#475569"),
    ("marco_bronce", "marco", "Marco de bronce", 30, "#CD7F32"),
    ("marco_plata", "marco", "Marco de plata", 50, "#9AA6B8"),
    ("marco_oro", "marco", "Marco de oro", 80, "#F2B705"),
    ("marco_diamante", "marco", "Marco de diamante", 120, "#4F9DFF"),
    ("marco_arcoiris", "marco", "Marco arcoíris", 150, "arcoiris"),
    ("tit_aprendiz", "titulo", "Aprendiz de Python", 10, "Aprendiz de Python"),
    ("tit_bugs", "titulo", "Cazador de bugs", 40, "Cazador de bugs"),
    ("tit_bucles", "titulo", "Maestro de los bucles", 60, "Maestro de los bucles"),
    ("tit_recursion", "titulo", "Domador de la recursión", 100, "Domador de la recursión"),
    ("tit_algoritmos", "titulo", "Arquitecto de algoritmos", 150, "Arquitecto de algoritmos"),
    ("tit_leyenda", "titulo", "Leyenda de PyAventura", 300, "Leyenda de PyAventura"),
    ("anim_saltito", "animacion", "Saltito", 30, "saltito"),
    ("anim_flotar", "animacion", "Flotar", 40, "flotar"),
    ("anim_latido", "animacion", "Latido", 50, "latido"),
    ("anim_destello", "animacion", "Destellos", 90, "destello"),
    ("anim_arcoiris", "animacion", "Arcoíris", 140, "arcoiris"),
    ("tema_oceano", "tema", "Editor Océano", 60, "oceano"),
    ("tema_bosque", "tema", "Editor Bosque", 60, "bosque"),
    ("tema_dulce", "tema", "Editor Dulce", 60, "dulce"),
    ("tema_contraste", "tema", "Editor Alto contraste", 40, "contraste"),
]
CATEGORIAS = [("personaje", "Personajes"), ("animacion", "Animaciones"), ("color", "Colores de avatar"), ("marco", "Marcos"), ("titulo", "Títulos"), ("tema", "Temas del editor")]
_POR_ID = {x[0]: x for x in CATALOGO}


def articulo(id_):
    return _POR_ID[id_]


def comprar(perfil, id_):
    """Devuelve True si se pudo comprar."""
    _, _, _, precio, _ = _POR_ID[id_]
    t = perfil["tienda"]
    if id_ in t["comprados"] or progreso.gemas(perfil) < precio:
        return False
    t["comprados"].append(id_)
    t["gastado"] += precio
    equipar(perfil, id_)
    return True


# Lo que trae cada perfil al empezar (siempre disponible y gratis).
ORIGINALES = {"personaje": "Inicial", "animacion": "Quieto", "color": "Color original", "marco": "Sin marco",
              "titulo": "Sin título", "tema": "Editor original"}


def equipar(perfil, id_):
    _, categoria, _, _, valor = _POR_ID[id_]
    t = perfil["tienda"]
    t["equipado"][categoria] = id_
    if categoria == "color":
        t.setdefault("color_original", perfil["color"])   # para poder volver al color del inicio
        perfil["color"] = valor


def color_original(perfil):
    return perfil["tienda"].get("color_original", perfil["color"])


def quitar(perfil, categoria):
    """Vuelve a lo original de esa categoría."""
    t = perfil["tienda"]
    t["equipado"].pop(categoria, None)
    if categoria == "color":
        perfil["color"] = color_original(perfil)


def equipado(perfil, categoria):
    """El valor equipado de una categoría (o None)."""
    id_ = perfil.get("tienda", {}).get("equipado", {}).get(categoria)
    return _POR_ID[id_][4] if id_ in _POR_ID else None


def marco(perfil):
    return equipado(perfil, "marco")


def titulo(perfil):
    return equipado(perfil, "titulo")


def personaje(perfil):
    return equipado(perfil, "personaje")


def animacion(perfil):
    return equipado(perfil, "animacion")


def tema_editor(perfil):
    return equipado(perfil, "tema") or "noche"
