"""Explicación detallada de un error: qué respondiste, qué era correcto, por qué,
y la ejecución paso a paso del código (el tuyo o la solución)."""
import re
import tkinter as tk

from ..config import C
from ..ejecutor import normalizar
from .pasoapaso import cargar_visor
from .widgets import F, Desplazable, bloque_codigo, boton_suave, etiqueta, px

_ANCHO = [px(800)]  # ancho de los textos: se ajusta al de la ventana


def _caja(parent, rotulo, texto, borde, mono=True):
    marco = tk.Frame(parent, bg=C["fondo"])
    etiqueta(marco, rotulo, "peque_negrita", fg=C["suave"]).pack(anchor="w")
    tk.Label(marco, text=texto or "(nada)", font=F["mono"] if mono else F["normal"], bg=C["tarjeta"],
             fg=C["texto"], justify="left", anchor="w", padx=px(12), pady=px(6), highlightthickness=2,
             highlightbackground=borde, wraplength=px(420)).pack(anchor="w", fill="x")
    return marco


def _seccion(parent, titulo):
    etiqueta(parent, titulo, "subtitulo").pack(anchor="w", pady=(px(16), px(4)))


def _diferencias(obtenido, esperado):
    """Lista de frases comparando la salida línea por línea."""
    a = normalizar(obtenido).split("\n") if obtenido.strip() else []
    b = normalizar(esperado).split("\n") if esperado.strip() else []
    frases = []
    for k in range(max(len(a), len(b))):
        x = a[k] if k < len(a) else None
        y = b[k] if k < len(b) else None
        if x == y:
            frases.append((f"Línea {k + 1}: «{x}» ✓", "ok"))
        elif x is None:
            frases.append((f"Línea {k + 1}: faltó mostrar «{y}».", "mal"))
        elif y is None:
            frases.append((f"Línea {k + 1}: mostró «{x}», que no debía aparecer.", "mal"))
        else:
            frases.append((f"Línea {k + 1}: mostró «{x}», pero debía mostrar «{y}».", "mal"))
    return frases


def _codigo_para_trazar(item, correcta):
    """El código de la pregunta listo para ejecutarse paso a paso, o None."""
    codigo = item.get("codigo")
    if codigo and "___" in codigo:
        return codigo.replace("___", correcta)
    if "contexto" in item:
        return item["contexto"] + f"\nprint({correcta})"
    if codigo and item.get("es_salida"):
        return item.get("oculto", "") + codigo
    return None


def ventana_explicacion(parent, fallo, al_ver_solucion=None, puede_solucion=True):
    """fallo: {"item", "tipo", "dada", "correcta"} o, en programas, {"item", "tipo", "res", "codigo"}."""
    win = tk.Toplevel(parent)
    win.title("Explicación detallada")
    win.configure(bg=C["fondo"])
    win.transient(parent.winfo_toplevel())
    ancho, alto = min(px(1060), win.winfo_screenwidth() - 60), min(px(720), win.winfo_screenheight() - 100)
    win.geometry(f"{ancho}x{alto}")
    _ANCHO[0] = ancho - px(110)
    win.bind("<Escape>", lambda e=None: win.destroy())
    zona = Desplazable(win)
    zona.pack(fill="both", expand=True)
    cont = tk.Frame(zona.interior, bg=C["fondo"], padx=px(24), pady=px(16))
    cont.pack(fill="both", expand=True)
    if fallo["tipo"] == "programa":
        _explicar_programa(cont, fallo, al_ver_solucion, puede_solucion)
    else:
        _explicar_respuesta(cont, fallo)
    win.focus_set()
    return win


def _explicar_respuesta(cont, fallo):
    item = fallo["item"]
    etiqueta(cont, item["pregunta"], "subtitulo", wraplength=_ANCHO[0], justify="left").pack(anchor="w")
    if item.get("codigo"):
        bloque_codigo(cont, item["codigo"]).pack(anchor="w", pady=px(8))
    fila = tk.Frame(cont, bg=C["fondo"])
    fila.pack(anchor="w", pady=(px(8), px(0)))
    _caja(fila, "Tu respuesta", fallo["dada"], C["naranja"]).pack(side="left", anchor="n", padx=(px(0), px(14)))
    _caja(fila, "Respuesta correcta", fallo["correcta"], C["exito"]).pack(side="left", anchor="n")
    _seccion(cont, "Por qué")
    from .texto_rico import TextoCodigo
    TextoCodigo(cont, item.get("explicacion") or "—", codigo=item.get("codigo"),
                ancho_px=_ANCHO[0] / max(0.5, px(1000) / 1000)).pack(anchor="w", fill="x")
    codigo = _codigo_para_trazar(item, fallo["correcta"])
    if codigo:
        _seccion(cont, "Así lo ejecuta Python, paso a paso")
        etiqueta(cont, "Usa ◀ ▶ o las flechas del teclado: las operaciones largas se calculan de a una parte.", "peque",
                 fg=C["suave"]).pack(anchor="w", pady=(px(0), px(6)))
        caja = tk.Frame(cont, bg=C["fondo"])
        caja.pack(fill="x")
        cargar_visor(caja, codigo, item.get("entrada", ""))


def _explicar_programa(cont, fallo, al_ver_solucion, puede_solucion):
    item, res, codigo = fallo["item"], fallo["res"], fallo["codigo"]
    _seccion(cont, "En qué te equivocaste")
    if res.entrada:
        etiqueta(cont, f"La app probó tu programa con la entrada: {res.entrada}", "normal",
                 wraplength=_ANCHO[0], justify="left").pack(anchor="w", pady=(px(0), px(6)))
    if res.tipo == "salida":
        fila = tk.Frame(cont, bg=C["fondo"])
        fila.pack(anchor="w", pady=(px(4), px(8)))
        _caja(fila, "Tu programa mostró", res.obtenido, C["naranja"]).pack(side="left", anchor="n", padx=(px(0), px(14)))
        _caja(fila, "Debía mostrar", res.esperado, C["exito"]).pack(side="left", anchor="n")
        for frase, estado in _diferencias(res.obtenido, res.esperado):
            etiqueta(cont, frase, "normal", fg=C["exito_texto"] if estado == "ok" else C["calido_texto"],
                     wraplength=_ANCHO[0], justify="left").pack(anchor="w")
    elif res.tipo == "error":
        lineas = codigo.split("\n")
        m = re.search(r"línea (\d+)", res.mensaje)
        num = int(m.group(1)) if m else None
        if num and 0 < num <= len(lineas):
            etiqueta(cont, f"Python se detuvo en la línea {num}:", "normal").pack(anchor="w")
            bloque_codigo(cont, lineas[num - 1].strip() or " ").pack(anchor="w", pady=px(6))
        etiqueta(cont, res.mensaje, "normal", fg=C["calido_texto"], wraplength=_ANCHO[0], justify="left").pack(anchor="w")
    else:
        etiqueta(cont, res.mensaje, "normal", fg=C["calido_texto"], wraplength=_ANCHO[0], justify="left").pack(anchor="w")
    if res.sugerencia:
        etiqueta(cont, "Idea: " + res.sugerencia, "normal", fg=C["primario"], wraplength=_ANCHO[0],
                 justify="left").pack(anchor="w", pady=(px(8), px(0)))

    botones = tk.Frame(cont, bg=C["fondo"])
    botones.pack(anchor="w", pady=(px(14), px(0)))
    zona_pasos = tk.Frame(cont, bg=C["fondo"])
    zona_pasos.pack(fill="x")
    entrada = res.entrada_cruda or (item["pruebas"][0]["entrada"] if item.get("pruebas") else "")

    def mis_pasos():
        b_mio.pack_forget()
        _seccion(zona_pasos, "Tu programa, paso a paso")
        caja = tk.Frame(zona_pasos, bg=C["fondo"])
        caja.pack(fill="x")
        cargar_visor(caja, codigo, entrada)

    def solucion():
        b_sol.pack_forget()
        if al_ver_solucion:
            al_ver_solucion()
        _seccion(zona_pasos, "La solución")
        if item.get("pista"):
            etiqueta(zona_pasos, "Idea: " + item["pista"], "normal", wraplength=_ANCHO[0], justify="left").pack(anchor="w")
        bloque_codigo(zona_pasos, item["solucion"]).pack(anchor="w", pady=px(8))
        etiqueta(zona_pasos, "La solución, paso a paso, con la misma entrada:", "peque_negrita",
                 fg=C["suave"]).pack(anchor="w")
        caja = tk.Frame(zona_pasos, bg=C["fondo"])
        caja.pack(fill="x")
        cargar_visor(caja, item["solucion"], entrada)

    b_mio = boton_suave(botones, "▶  Ver mi programa paso a paso", mis_pasos, fuente=F["peque_negrita"])
    b_mio.pack(side="left", padx=(px(0), px(8)))
    if puede_solucion:
        b_sol = boton_suave(botones, "Ver la solución explicada", solucion, fuente=F["peque_negrita"])
        b_sol.pack(side="left")
    else:
        etiqueta(botones, "La solución se muestra al terminar los intentos.", "peque", fg=C["suave"]).pack(side="left")
