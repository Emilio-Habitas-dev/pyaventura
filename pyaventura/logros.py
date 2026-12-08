"""7 logros, cada uno con 5 niveles de mejora (Bronce → Diamante)."""

# Gemas que se reclaman al alcanzar cada nivel (Bronce → Diamante).
RECOMPENSAS = [5, 10, 15, 20, 30]

NIVELES = [
    {"nombre": "Bronce", "color": "#CD7F32"},
    {"nombre": "Plata", "color": "#9AA6B8"},
    {"nombre": "Oro", "color": "#F2B705"},
    {"nombre": "Platino", "color": "#3CC9B4"},
    {"nombre": "Diamante", "color": "#4F9DFF"},
]


def _lecciones(p):
    return sum(1 for v in p["lecciones"].values() if v.get("completada"))


LOGROS = [
    {"id": "racha", "nombre": "Llama Eterna", "simbolo": "llama",
     "texto": "Mantén una racha de {n} días seguidos",
     "umbrales": [3, 7, 14, 30, 60], "valor": lambda p: p["racha"]["maxima"]},
    {"id": "lecciones", "nombre": "Estudiante Estrella", "simbolo": "libro",
     "texto": "Completa {n} lecciones distintas",
     "umbrales": [1, 15, 40, 70, 100], "valor": _lecciones},
    {"id": "razonamiento", "nombre": "Mente Brillante", "simbolo": "foco",
     "texto": "Resuelve {n} problemas de razonamiento",
     "umbrales": [3, 10, 20, 35, 50], "valor": lambda p: p["stats"]["razonamiento"]},
    {"id": "codigo", "nombre": "Manos al Código", "simbolo": "</>",
     "texto": "Escribe {n} programas correctos",
     "umbrales": [3, 10, 25, 45, 70], "valor": lambda p: p["stats"]["codigo"]},
    {"id": "perfectas", "nombre": "Perfeccionista", "simbolo": "100",
     "texto": "Termina {n} lecciones sin ningún error",
     "umbrales": [1, 3, 7, 12, 20], "valor": lambda p: p["stats"]["perfectas"]},
    {"id": "rapidas", "nombre": "Rayo Veloz", "simbolo": "»",
     "texto": "Termina {n} lecciones en menos de 3 min o retos relámpago con ★★★",
     "umbrales": [1, 3, 7, 12, 20], "valor": lambda p: p["stats"]["rapidas"]},
    {"id": "certificados", "nombre": "Maestro de Proyectos", "simbolo": "★",
     "texto": "Aprueba {n} proyectos finales de sección",
     "umbrales": [1, 4, 8, 14, 20],
     "valor": lambda p: sum(1 for v in p["examenes"].values() if v.get("aprobado"))},
]


_SINGULAR = [("lecciones distintas", "lección"), ("días seguidos", "día"), ("lecciones", "lección"), ("problemas", "problema"),
             ("programas correctos", "programa correcto"), ("retos relámpago", "reto relámpago"), ("proyectos finales", "proyecto final")]


def texto_meta(logro, n):
    """«Termina 1 lección» en vez de «Termina 1 lecciones»."""
    texto = logro["texto"].format(n=n)
    if n == 1:
        for plural, singular in _SINGULAR:
            texto = texto.replace(plural, singular)
    return texto


def nivel_actual(perfil, logro):
    valor = logro["valor"](perfil)
    return sum(1 for u in logro["umbrales"] if valor >= u), valor


def evaluar(perfil):
    """Actualiza los logros del perfil y devuelve los nuevos niveles
    desbloqueados: lista de (logro, nivel 1-5)."""
    nuevos = []
    for logro in LOGROS:
        nivel, _ = nivel_actual(perfil, logro)
        antes = perfil["logros"].get(logro["id"], 0)
        for n in range(antes + 1, nivel + 1):
            nuevos.append((logro, n))
        perfil["logros"][logro["id"]] = max(antes, nivel)
    return nuevos


# ── Recompensas en gemas ──────────────────────────────────────────────────
def nivel_logrado(perfil, logro):
    return max(perfil["logros"].get(logro["id"], 0), nivel_actual(perfil, logro)[0])


def por_reclamar(perfil, logro):
    """(gemas, niveles) que el estudiante ya ganó en este logro y todavía no reclamó."""
    reclamado = perfil.setdefault("logros_reclamados", {}).get(logro["id"], 0)
    alcanzado = nivel_logrado(perfil, logro)
    return sum(RECOMPENSAS[reclamado:alcanzado]), max(0, alcanzado - reclamado)


def reclamar(perfil, logro):
    """Suma a la tienda las gemas pendientes de un logro. Devuelve cuántas se sumaron."""
    gemas, _ = por_reclamar(perfil, logro)
    if gemas:
        perfil["tienda"]["bonus"] = perfil["tienda"].get("bonus", 0) + gemas
        perfil["logros_reclamados"][logro["id"]] = nivel_logrado(perfil, logro)
    return gemas


def total_por_reclamar(perfil):
    return sum(por_reclamar(perfil, l)[0] for l in LOGROS)
