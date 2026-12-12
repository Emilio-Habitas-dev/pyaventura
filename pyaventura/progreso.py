"""Perfiles de estudiantes (varios por computadora, ideal para salones),
XP, niveles y racha diaria. Todo se guarda en archivos JSON pequeños."""
import json
import os
import uuid
from datetime import date, datetime, timedelta

from .config import CERTIFICADOS, PERFILES


def _plantilla():
    return {
        "id": "", "nombre": "", "color": "#5B5BD6", "creado": "", "ultimo_uso": "",
        "xp": 0,
        "lecciones": {},       # id -> {completada, veces, mejor_errores, mejor_tiempo}
        "examenes": {},        # proyectos finales: etapa -> {aprobado, mejor_nota}
                               # (se llama «examenes» por compatibilidad con perfiles antiguos)
        "relampago": {},       # etapa -> {mejor, estrellas, veces}
        "legendario": {},      # etapa -> {mejor, veces, superado}: reto legendario (sin errores, 10 s)
        "subida_nivel": None,  # {nivel, gemas}: regalo de nivel por reclamar
        "saltos": {},          # etapa -> {fecha, nota}: superada con examen de salto
        "omitidas": [],        # secciones de NumPy/Pandas saltadas porque no se pudieron instalar
        "desafios": {},        # fecha -> {id, completado, sin_ayuda}: desafíos del día
        "certificados": {},    # (versiones anteriores: certificados por sección)
        "diplomas": {},        # etapa grande (E1/E2) -> {archivo, codigo, fecha, nota, nivel}    # etapa -> {archivo, codigo, fecha, nota, nivel}
        "racha": {"actual": 0, "maxima": 0, "ultimo_dia": ""},
        "stats": {"razonamiento": 0, "codigo": 0, "perfectas": 0, "rapidas": 0, "desafios": 0},
        "logros": {},          # logro -> nivel alcanzado (0-5)
        "ajustes": {"ligero": False, "letra_grande": False, "sonido": True, "oscuro": False,
                    "guardar_leccion": True, "atajos": True},
        "leccion_en_curso": None,   # lección o proyecto a medias para continuar (ver leccion.py)
        "zona_libre": 'print("¡Hola desde la zona libre!")\n',
        "xp_semana": {"semana": "", "xp": 0},      # para el ranking semanal
        "tienda": {"gastado": 0, "comprados": [], "equipado": {}, "bonus": 0},  # bonus: gemas de logros
        "logros_reclamados": {},   # logro -> último nivel cuyas gemas ya se reclamaron
    }


def _completar(perfil):
    """Rellena claves que falten (perfiles de versiones anteriores)."""
    base = _plantilla()
    for k, v in base.items():
        if k not in perfil:
            perfil[k] = v
        elif isinstance(v, dict) and k in ("racha", "stats", "ajustes", "tienda", "xp_semana"):
            for k2, v2 in v.items():
                perfil[k].setdefault(k2, v2)
    return perfil


def crear(nombre, color):
    p = _plantilla()
    p.update(id=uuid.uuid4().hex[:12], nombre=nombre.strip()[:24], color=color,
             creado=datetime.now().isoformat(timespec="seconds"))
    guardar(p)
    return p


def guardar(perfil, uso=True):
    """uso=False: guardar sin marcar el perfil como usado ahora (p. ej. al entregar premios)."""
    if uso:
        perfil["ultimo_uso"] = datetime.now().isoformat(timespec="seconds")
    ruta = PERFILES / f"{perfil['id']}.json"
    tmp = ruta.with_suffix(".tmp")
    tmp.write_text(json.dumps(perfil, ensure_ascii=False, indent=1), encoding="utf-8")
    os.replace(tmp, ruta)  # escritura atómica: no se corrompe si se apaga la PC


def listar():
    perfiles = []
    for ruta in PERFILES.glob("*.json"):
        try:
            perfiles.append(_completar(json.loads(ruta.read_text(encoding="utf-8"))))
        except (OSError, ValueError):
            continue
    return sorted(perfiles, key=lambda p: p.get("ultimo_uso", ""), reverse=True)


# ── Papelera: un perfil borrado se puede recuperar durante 14 días ─────────
DIAS_PAPELERA = 14
PAPELERA = PERFILES.parent / "papelera"


def borrar(perfil):
    """No se elimina: pasa a la papelera con la fecha de borrado."""
    origen = PERFILES / f"{perfil['id']}.json"
    try:
        datos = json.loads(origen.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        datos = dict(perfil)
    datos["borrado_en"] = datetime.now().isoformat(timespec="seconds")
    try:
        PAPELERA.mkdir(parents=True, exist_ok=True)
        (PAPELERA / f"{perfil['id']}.json").write_text(json.dumps(datos, ensure_ascii=False, indent=1),
                                                         encoding="utf-8")
        origen.unlink()
    except OSError:
        pass


def dias_restantes(perfil_borrado, ahora=None):
    borrado = datetime.fromisoformat(perfil_borrado["borrado_en"])
    quedan = borrado + timedelta(days=DIAS_PAPELERA) - (ahora or datetime.now())
    return max(0, quedan.days + (1 if quedan.seconds else 0))


def listar_borrados():
    """Perfiles en la papelera que todavía se pueden recuperar. Los vencidos se eliminan."""
    borrados = []
    if not PAPELERA.exists():
        return borrados
    for ruta in PAPELERA.glob("*.json"):
        try:
            datos = json.loads(ruta.read_text(encoding="utf-8"))
            vencido = datetime.fromisoformat(datos["borrado_en"]) + timedelta(days=DIAS_PAPELERA) < datetime.now()
        except (OSError, ValueError, KeyError):
            continue
        if vencido:
            try:
                ruta.unlink()
            except OSError:
                pass
        else:
            borrados.append(datos)
    return sorted(borrados, key=lambda p: p["borrado_en"], reverse=True)


# ── Llevar el progreso a otra computadora (Ajustes → Exportar / Importar) ──
FORMATO_EXPORTADO = "pyaventura-perfil"


def exportar(perfil, destino):
    """Guarda el perfil en un solo archivo, con sus diplomas en PDF adentro."""
    import base64
    from pathlib import Path
    pdfs = {}
    for etapa, reg in perfil.get("diplomas", {}).items():
        try:
            pdfs[etapa] = base64.b64encode(Path(reg["archivo"]).read_bytes()).decode("ascii")
        except (OSError, KeyError, TypeError):
            pass
    datos = {"formato": FORMATO_EXPORTADO, "version": 1, "perfil": perfil, "diplomas_pdf": pdfs}
    Path(destino).write_text(json.dumps(datos, ensure_ascii=False), encoding="utf-8")


def leer_exportado(origen):
    """(perfil, pdfs) de un archivo exportado, sin guardar nada. ValueError si no es válido."""
    from pathlib import Path
    try:
        datos = json.loads(Path(origen).read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, ValueError):
        raise ValueError("no se pudo leer")
    perfil = datos.get("perfil") if isinstance(datos, dict) else None
    if datos.get("formato") != FORMATO_EXPORTADO or not isinstance(perfil, dict) or not perfil.get("id") \
            or not perfil.get("nombre"):
        raise ValueError("no es un perfil de PyAventura")
    return _completar(perfil), datos.get("diplomas_pdf") or {}


def existe(perfil_id):
    return (PERFILES / f"{perfil_id}.json").exists()


def importar(origen):
    """Guarda en esta computadora el perfil del archivo. Si ya había uno con el mismo id,
    ese pasa a la papelera (se puede recuperar durante 14 días). Devuelve el perfil."""
    import base64
    import re
    perfil, pdfs = leer_exportado(origen)
    CERTIFICADOS.mkdir(parents=True, exist_ok=True)
    for etapa, reg in list(perfil["diplomas"].items()):
        nombre = re.split(r"[\\/]", str(reg.get("archivo", "")))[-1] or f"Diploma_{etapa}.pdf"
        ruta = CERTIFICADOS / nombre
        try:
            ruta.write_bytes(base64.b64decode(pdfs[etapa]))
            reg["archivo"] = str(ruta)
        except (KeyError, ValueError, OSError):
            del perfil["diplomas"][etapa]   # sin su PDF: la app lo vuelve a crear al abrir el perfil
    perfil["leccion_en_curso"] = None
    if existe(perfil["id"]):
        anterior = json.loads((PERFILES / f"{perfil['id']}.json").read_text(encoding="utf-8"))
        borrar(anterior)
    guardar(perfil, uso=False)
    return perfil


def restaurar(perfil_id):
    ruta = PAPELERA / f"{perfil_id}.json"
    datos = json.loads(ruta.read_text(encoding="utf-8"))
    datos.pop("borrado_en", None)
    guardar(_completar(datos))
    ruta.unlink()
    return datos


# ── XP ────────────────────────────────────────────────────────────────────
def _semana(d=None):
    año, semana, _ = (d or date.today()).isocalendar()
    return f"{año}-S{semana:02d}"


# Regalo al subir de nivel: queda pendiente hasta que se reclama en la celebración
# («¡Subiste de nivel!» con confeti, ver ui/celebracion.py).
REGALO_PRIMER_NIVEL, REGALO_NIVEL = 5, 10


def reclamar_subida_nivel(perfil):
    """Suma las gemas del regalo de nivel pendiente. Devuelve cuántas."""
    subida = perfil.get("subida_nivel")
    if not subida:
        return 0
    perfil["tienda"]["bonus"] = perfil["tienda"].get("bonus", 0) + subida["gemas"]
    perfil["subida_nivel"] = None
    return subida["gemas"]


def sumar_xp(perfil, cantidad):
    """Suma XP al total y al de la semana (para el ranking). Si sube de nivel, regala gemas."""
    nivel_antes = nivel_xp(perfil["xp"])[0]
    perfil["xp"] += cantidad
    nivel_despues = nivel_xp(perfil["xp"])[0]
    regalo = sum(REGALO_PRIMER_NIVEL if n == 2 else REGALO_NIVEL for n in range(nivel_antes + 1, nivel_despues + 1))
    if regalo:
        subida = perfil.get("subida_nivel") or {"nivel": 0, "gemas": 0}
        subida.update(nivel=nivel_despues, gemas=subida["gemas"] + regalo)
        perfil["subida_nivel"] = subida
    sem = perfil["xp_semana"]
    if sem["semana"] != _semana():
        if sem["semana"]:   # se guarda la semana que terminó, para entregar sus premios
            perfil["xp_semana_anterior"] = dict(sem)
        sem.update(semana=_semana(), xp=0)
    sem["xp"] += cantidad


def xp_de_la_semana(perfil):
    sem = perfil.get("xp_semana", {})
    return sem.get("xp", 0) if sem.get("semana") == _semana() else 0


# ── Premios del ranking semanal ───────────────────────────────────────────
# Cada lunes, al terminar la semana: XP de la semana → 1.º 30, 2.º 20, 3.º 10 gemas.
# Hace falta que compitan 2 perfiles o más.
PREMIOS_XP = [30, 20, 10]
RANKING = PERFILES.parent / "ranking.json"


def _semana_anterior_de(semana):
    año, num = semana.split("-S")
    lunes = date.fromisocalendar(int(año), int(num), 1)
    return _semana(lunes - timedelta(days=7))


def _xp_en_semana(perfil, semana):
    for clave in ("xp_semana", "xp_semana_anterior"):
        r = perfil.get(clave) or {}
        if r.get("semana") == semana:
            return r.get("xp", 0)
    return 0


def _dar_premio(perfil, semana, categoria, puesto, cantidad):
    """Deja el premio esperando: las gemas se suman cuando el estudiante lo reclama."""
    perfil.setdefault("premios_ranking", []).append(
        {"semana": semana, "categoria": categoria, "puesto": puesto, "gemas": cantidad, "reclamado": False})


def premiar_semanas(perfiles=None):
    """Entrega los premios de las semanas ya terminadas que todavía no se premiaron.
    Se llama al abrir la pantalla de perfiles. Devuelve [(perfil, premio), ...]."""
    try:
        estado = json.loads(RANKING.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        estado = {}
    actual = _semana()
    ultima = estado.get("ultima_premiada") or _semana_anterior_de(_semana_anterior_de(actual))
    perfiles = listar() if perfiles is None else perfiles
    semanas = sorted({r["semana"] for p in perfiles for r in (p.get("xp_semana"), p.get("xp_semana_anterior"))
                      if r and r.get("semana") and ultima < r["semana"] < actual})
    entregados, cambiados = [], {}
    for semana in semanas:
        if len(perfiles) < 2:
            continue
        orden = sorted(perfiles, key=lambda p: _xp_en_semana(p, semana), reverse=True)
        puesto, anterior = 0, None
        for k, p in enumerate(orden):
            valor = _xp_en_semana(p, semana)
            if valor <= 0:
                break
            if valor != anterior:
                puesto, anterior = k + 1, valor
            if puesto > len(PREMIOS_XP):
                break
            _dar_premio(p, semana, "xp", puesto, PREMIOS_XP[puesto - 1])
            entregados.append((p, p["premios_ranking"][-1]))
            cambiados[p["id"]] = p
    for p in cambiados.values():
        guardar(p, uso=False)
    estado["ultima_premiada"] = max([ultima] + semanas)
    try:
        RANKING.write_text(json.dumps(estado), encoding="utf-8")
    except OSError:
        pass
    return entregados


def premios_pendientes(perfil):
    return [r for r in perfil.get("premios_ranking", []) if not r.get("reclamado")]


def reclamar_premio(perfil, premio):
    if not premio.get("reclamado"):
        premio["reclamado"] = True
        perfil["tienda"]["bonus"] = perfil["tienda"].get("bonus", 0) + premio["gemas"]
    return premio["gemas"]


def gemas(perfil):
    """Moneda de la tienda: 1 gema cada 10 XP ganados, más las de logros, menos lo gastado."""
    t = perfil["tienda"]
    return perfil["xp"] // 10 + t.get("bonus", 0) - t["gastado"]


# ── XP y niveles ──────────────────────────────────────────────────────────
def nivel_xp(xp):
    """Devuelve (nivel, xp dentro del nivel, xp necesaria para subir)."""
    nivel, necesaria = 1, 100
    while xp >= necesaria:
        xp -= necesaria
        nivel += 1
        necesaria = 100 + (nivel - 1) * 50
    return nivel, xp, necesaria


# ── Racha ─────────────────────────────────────────────────────────────────
def _hoy():
    return date.today()


def estado_racha(perfil):
    """'activa' (ya practicó hoy), 'pendiente' (practicó ayer: ¡aún puede
    mantenerla!) o 'apagada'. Devuelve (estado, días visibles)."""
    r = perfil["racha"]
    if not r["ultimo_dia"]:
        return "apagada", 0
    ultimo = date.fromisoformat(r["ultimo_dia"])
    hoy = _hoy()
    if ultimo == hoy:
        return "activa", r["actual"]
    if ultimo == hoy - timedelta(days=1):
        return "pendiente", r["actual"]
    return "apagada", 0


def registrar_dia(perfil):
    """Llamar al terminar una lección. Devuelve True si la racha subió hoy."""
    r = perfil["racha"]
    hoy = _hoy()
    estado, _ = estado_racha(perfil)
    if estado == "activa":
        return False
    r["actual"] = r["actual"] + 1 if estado == "pendiente" else 1
    r["ultimo_dia"] = hoy.isoformat()
    r["maxima"] = max(r["maxima"], r["actual"])
    return True


# ── Desbloqueos ───────────────────────────────────────────────────────────
def leccion_completada(perfil, id_):
    return perfil["lecciones"].get(id_, {}).get("completada", False)


def proyecto_aprobado(perfil, etapa_id):
    return perfil["examenes"].get(etapa_id, {}).get("aprobado", False)


def etapa_saltada(perfil, etapa_id):
    return etapa_id in perfil["saltos"]


def aplicar_salto(perfil, seccion, nota):
    """Una sección superada con el examen de salto cuenta como COMPLETA: todas
    sus lecciones, su reto relámpago y su proyecto final (con la nota del examen)."""
    for lec in seccion["lecciones"]:
        reg = perfil["lecciones"].setdefault(lec["id"], {"completada": False, "veces": 0})
        reg["completada"] = True
    perfil["relampago"].setdefault(seccion["id"], {"mejor": 0, "estrellas": 0, "veces": 0, "por_salto": True})
    reg = perfil["examenes"].setdefault(seccion["id"], {"aprobado": False, "mejor_nota": 0})
    if not reg["aprobado"]:
        reg.update(aprobado=True, mejor_nota=max(reg["mejor_nota"], nota), por_salto=True)


def completar_saltos_pendientes(perfil, secciones):
    """Perfiles que saltaron secciones con una versión anterior: se completan ahora."""
    for s in secciones:
        if s["id"] in perfil["saltos"]:
            aplicar_salto(perfil, s, perfil["saltos"][s["id"]].get("nota", 0.75))


def etapa_omitida(perfil, etapa_id):
    """Omitida por no tener NumPy/Pandas (y todavía sin aprobar)."""
    return etapa_id in perfil["omitidas"] and not proyecto_aprobado(perfil, etapa_id)


def omitir(perfil, etapa_id):
    if etapa_id not in perfil["omitidas"]:
        perfil["omitidas"].append(etapa_id)


def etapa_superada(perfil, etapa_id):
    """Superada = proyecto aprobado, saltada con examen u omitida (deja pasar a la siguiente,
    pero no cuenta para el diploma)."""
    return (proyecto_aprobado(perfil, etapa_id) or etapa_saltada(perfil, etapa_id)
            or etapa_omitida(perfil, etapa_id))


def etapa_desbloqueada(perfil, etapas, indice):
    return indice == 0 or etapa_superada(perfil, etapas[indice - 1]["id"])


def primera_pendiente(perfil, etapas):
    """Índice de la primera etapa no superada (o None si están todas)."""
    for i, etapa in enumerate(etapas):
        if not etapa_superada(perfil, etapa["id"]):
            return i
    return None


def leccion_desbloqueada(perfil, etapas, i_etapa, i_leccion):
    if not etapa_desbloqueada(perfil, etapas, i_etapa):
        return False
    if i_leccion == 0 or etapa_saltada(perfil, etapas[i_etapa]["id"]):
        return True  # en una etapa saltada se puede repasar cualquier lección
    previa = etapas[i_etapa]["lecciones"][i_leccion - 1]["id"]
    return leccion_completada(perfil, previa)


def relampago_jugado(perfil, etapa_id):
    return etapa_id in perfil["relampago"]


def relampago_desbloqueado(perfil, etapas, i_etapa):
    etapa = etapas[i_etapa]
    if etapa_saltada(perfil, etapa["id"]):
        return True
    return (etapa_desbloqueada(perfil, etapas, i_etapa)
            and all(leccion_completada(perfil, l["id"]) for l in etapa["lecciones"]))


def proyecto_desbloqueado(perfil, etapas, i_etapa):
    """Se abre al terminar el reto relámpago (con cualquier puntaje). Si el
    proyecto ya estaba aprobado de antes, sigue abierto."""
    etapa_id = etapas[i_etapa]["id"]
    if etapa_saltada(perfil, etapa_id):
        return True  # quien la saltó puede hacer el proyecto para ganar el certificado
    return relampago_desbloqueado(perfil, etapas, i_etapa) and (
        relampago_jugado(perfil, etapa_id) or proyecto_aprobado(perfil, etapa_id))


def estrellas_relampago(aciertos, total):
    frac = aciertos / max(1, total)
    return 3 if frac >= 0.9 else 2 if frac >= 0.7 else 1 if frac >= 0.4 else 0


# ── Desafío del día ───────────────────────────────────────────────────────
DIAS = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]
MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
         "septiembre", "octubre", "noviembre", "diciembre"]


def fecha_bonita(d):
    return f"{DIAS[d.weekday()]} {d.day} de {MESES[d.month - 1]}"


def desafio_de_hoy(perfil, etapas, desafios, hoy=None):
    """Elige el desafío de hoy entre los que el estudiante ya puede resolver.
    Es el mismo para todos los que van en la misma etapa ese día, y no cambia
    durante el día aunque el estudiante avance de etapa."""
    hoy = hoy or _hoy()
    registro = perfil["desafios"].get(hoy.isoformat())
    if registro:
        guardado = next((d for d in desafios if d["id"] == registro["id"]), None)
        if guardado:
            return guardado
    pendiente = primera_pendiente(perfil, etapas)
    etapa_actual = len(etapas) if pendiente is None else pendiente + 1

    def permitido(d):
        if d["etapa"] > etapa_actual:
            return False
        etapa = etapas[d["etapa"] - 1]
        if etapa.get("librerias"):  # solo si ya usa NumPy/Pandas (están instalados)
            return (any(leccion_completada(perfil, l["id"]) for l in etapa["lecciones"])
                    or proyecto_aprobado(perfil, etapa["id"]))
        return True

    candidatos = [d for d in desafios if permitido(d)]
    return candidatos[hoy.toordinal() % len(candidatos)]


def desafio_completado(perfil, hoy=None):
    hoy = hoy or _hoy()
    return perfil["desafios"].get(hoy.isoformat(), {}).get("completado", False)


def ultimos_dias_desafio(perfil, n=7):
    """Lista de (fecha, completado) de los últimos n días (el último es hoy)."""
    hoy = _hoy()
    return [(d, perfil["desafios"].get(d.isoformat(), {}).get("completado", False))
            for d in (hoy - timedelta(days=k) for k in range(n - 1, -1, -1))]


# ── Diplomas (uno por etapa grande) ───────────────────────────────────────
def secciones_aprobadas(perfil, secciones):
    return [s for s in secciones if proyecto_aprobado(perfil, s["id"])]


def etapa_completa(perfil, secciones):
    """La etapa se completa cuando se aprueban los proyectos finales de TODAS sus secciones."""
    return len(secciones_aprobadas(perfil, secciones)) == len(secciones)


def nota_etapa(perfil, secciones):
    notas = [perfil["examenes"].get(s["id"], {}).get("mejor_nota", 0) for s in secciones]
    return sum(notas) / max(1, len(notas))
