"""Reto relámpago: preguntas cortas con cuenta regresiva para agilizar la mente."""
import random
import time
import tkinter as tk

from .. import logros, progreso, sonido
from ..config import C
from ..ejecutor import comparar
from .leccion import PantallaResultado, _normalizar_respuesta
from .widgets import F, BarraProgreso, Boton, Desplazable, Tarjeta, bloque_codigo, etiqueta, px

PUNTOS_ACIERTO = 10
BONUS_COMBO = 5          # desde 3 aciertos seguidos
PAUSA_BIEN, PAUSA_MAL = 1100, 2200   # ms que se muestra el resultado antes de seguir

# Reto legendario: se abre al jugar el relámpago de la sección. Más preguntas (distintas a las
# del relámpago), 12 segundos cada una y cada acierto vale el doble de puntos.
LEGENDARIO_PREGUNTAS, LEGENDARIO_SEGUNDOS = 20, 12
XP_LEGENDARIO_PERFECTO = 60     # la primera vez que se responden todas bien
COLOR_LEGENDARIO = "#7C3AED"


def _sirve_legendario(p):
    """Preguntas escritas que se corrigen sin ejecutar código (caben en 12 segundos)."""
    return p["tipo"] == "escribir" and "contexto" not in p and "___" not in (p.get("codigo") or "")


def _generar_preguntas(cantidad):
    """«¿Qué imprime?» con números, variables y textos, para completar el reto cuando la
    sección tiene pocas preguntas propias. La respuesta sale de ejecutar el mismo código."""
    import contextlib
    import io
    generadas, vistas = [], set()
    while len(generadas) < cantidad:
        a, b, c = random.randint(2, 12), random.randint(2, 9), random.randint(1, 6)
        op1, op2 = random.choice("+-*"), random.choice(["+", "-", "*", "//", "%"])
        codigo = random.choice([
            f"print({a} {op1} {b} {op2} {c})",
            f"x = {a}\nx = x {op1} {b}\nprint(x)",
            f"print(({a} {op1} {b}) {op2} {c})",
            f'print("{random.choice(["ja", "na", "ok", "py"])}" * {c})',
            f'print(len("{random.choice(["python", "codigo", "bucle", "lista", "variable"])}") {op1} {c})',
            f"a = {a}\nb = {b}\na, b = b, a\nprint(a - b)",
        ])
        if codigo in vistas:
            continue
        vistas.add(codigo)
        salida = io.StringIO()
        with contextlib.redirect_stdout(salida):
            exec(codigo, {})
        generadas.append({"tipo": "escribir", "pregunta": "¿Qué imprime?", "codigo": codigo,
                          "respuestas": [salida.getvalue().strip()], "explicacion": "", "entrada": ""})
    return generadas


def preguntas_legendario(secciones, etapa):
    """Preguntas DISTINTAS a las de los retos relámpago: primero las escritas de las lecciones y
    el examen de esta sección, después las de secciones anteriores y, si faltan, generadas."""
    relampago = {(p["pregunta"], p.get("codigo")) for s in secciones for p in s["relampago"]}
    i = secciones.index(etapa)

    def propias(s):
        lista = [p for l in s["lecciones"] for p in l["pasos"] if _sirve_legendario(p)]
        lista += [p for p in s["examen"] if _sirve_legendario(p)]
        random.shuffle(lista)
        return lista

    anteriores = [p for s in secciones[:i] for p in propias(s)]
    random.shuffle(anteriores)
    vistas, elegidas = set(relampago), []
    for p in propias(etapa) + anteriores:
        clave = (p["pregunta"], p.get("codigo"))
        if clave not in vistas:
            vistas.add(clave)
            elegidas.append(p)
    elegidas = elegidas[:LEGENDARIO_PREGUNTAS]
    if len(elegidas) < LEGENDARIO_PREGUNTAS:
        elegidas += _generar_preguntas(LEGENDARIO_PREGUNTAS - len(elegidas))
        random.shuffle(elegidas)
    return elegidas


class PantallaRelampago(tk.Frame):
    def __init__(self, app, etapa, legendario=False):
        super().__init__(app, bg=C["fondo"])
        self.app, self.etapa, self.legendario = app, etapa, legendario
        if legendario:
            from ..contenido import SECCIONES
            self.items = preguntas_legendario(SECCIONES, etapa)
        else:
            self.items = list(etapa["relampago"])
            random.shuffle(self.items)  # cada partida en otro orden
        self.i = -1
        self.puntos = 0
        self.aciertos = 0
        self.combo = 0
        self.fallos = []
        self.estado = "intro"
        self._tarea = None
        self._intervalo = 250 if app.ligero else 100
        self.inicio = time.monotonic()

        cab = tk.Frame(self, bg=C["fondo"], padx=px(18), pady=px(10))
        cab.pack(fill="x")
        cerrar = etiqueta(cab, "✕", "subtitulo", fg=C["suave"], cursor="hand2")
        cerrar.pack(side="left")
        cerrar.bind("<Button-1>", lambda e=None: self._salir())
        nombre = "Reto legendario" if legendario else "Reto relámpago"
        etiqueta(cab, f"{nombre} · Sección {etapa['numero']}: {etapa['titulo']}", "negrita",
                 fg=COLOR_LEGENDARIO if legendario else etapa["color"]).pack(side="left", padx=px(14))
        self.lbl_puntos = etiqueta(cab, "", "subtitulo", fg=C["naranja"])
        self.lbl_puntos.pack(side="right")

        self.cuerpo = Desplazable(self)
        self.cuerpo.pack(fill="both", expand=True)
        self._intro()

    # ── utilidades ───────────────────────────────────────────────────────
    def _limpiar(self):
        for w in self.cuerpo.interior.winfo_children():
            w.destroy()
        self.zona = tk.Frame(self.cuerpo.interior, bg=C["fondo"])
        self.zona.pack(pady=px(24), padx=px(24))

    def _programar(self, ms, funcion):
        self._cancelar()
        self._tarea = self.after(ms, funcion)

    def _cancelar(self):
        if self._tarea:
            self.after_cancel(self._tarea)
            self._tarea = None

    def destroy(self):
        self._cancelar()
        super().destroy()

    def _salir(self):
        self._cancelar()
        self.app.ir_inicio()

    # ── intro y cuenta regresiva ─────────────────────────────────────────
    def _intro(self):
        if self.legendario:
            self._intro_legendario()
            return
        self._limpiar()
        t = Tarjeta(self.zona, padding=26)
        t.pack()
        tk.Label(t, text="  PENSAMIENTO RÁPIDO  ", font=F["peque_negrita"], bg=C["naranja"],
                 fg="#FFFFFF").pack(anchor="w", pady=(px(0), px(8)))
        etiqueta(t, "Reto relámpago", "enorme").pack(anchor="w")
        segundos = sorted({it["segundos"] for it in self.items})
        etiqueta(t, f"{len(self.items)} preguntas · {segundos[0]} a {segundos[-1]} s cada una · Enter responde",
                 "normal", wraplength=620, justify="left").pack(anchor="w", pady=px(8))
        etiqueta(t, f"• Acierto: {PUNTOS_ACIERTO} + segundos restantes\n"
                 f"• Combo (3 seguidos): +{BONUS_COMBO}\n"
                 "• ★ 40 % · ★★ 70 % · ★★★ 90 %",
                 "normal", fg=C["suave"], justify="left").pack(anchor="w")
        previo = self.app.perfil["relampago"].get(self.etapa["id"])
        if previo:
            etiqueta(t, f"Récord: {previo['mejor']} puntos  {'★' * previo['estrellas']}"
                     f"{'☆' * (3 - previo['estrellas'])}", "subtitulo",
                     fg=C["naranja"]).pack(anchor="w", pady=(px(12), px(0)))
        fila = tk.Frame(t, bg=C["tarjeta"])
        fila.pack(anchor="w", pady=(px(18), px(0)))
        Boton(fila, "¡Empezar!", self._cuenta_atras, color=C["naranja"], padx=px(30)).pack(side="left")
        if previo and not previo.get("por_salto"):   # ya jugó el relámpago: se abre el legendario
            Boton(fila, "Reto legendario  →", self._ir_legendario, color=COLOR_LEGENDARIO,
                  padx=px(20)).pack(side="left", padx=px(12))

    def _ir_legendario(self):
        self.app.ir_relampago(self.etapa, legendario=True)

    def _intro_legendario(self):
        self._limpiar()
        t = Tarjeta(self.zona, padding=26)
        t.pack()
        tk.Label(t, text="  MODO LEGENDARIO  ", font=F["peque_negrita"], bg=COLOR_LEGENDARIO,
                 fg="#FFFFFF").pack(anchor="w", pady=(px(0), px(8)))
        etiqueta(t, "Reto legendario", "enorme", fg=COLOR_LEGENDARIO).pack(anchor="w")
        etiqueta(t, f"{len(self.items)} preguntas · {LEGENDARIO_SEGUNDOS} s cada una · Enter responde",
                 "normal", wraplength=620, justify="left").pack(anchor="w", pady=px(8))
        etiqueta(t, f"• Puntos dobles: {2 * PUNTOS_ACIERTO} + el doble de los segundos restantes\n"
                 f"• Combo (3 seguidos): +{2 * BONUS_COMBO}\n"
                 "• Preguntas distintas a las del reto relámpago\n"
                 f"• Todas bien: +{XP_LEGENDARIO_PERFECTO} XP extra",
                 "normal", fg=C["suave"], justify="left").pack(anchor="w")
        previo = self.app.perfil.get("legendario", {}).get(self.etapa["id"])
        if previo and "puntos" in previo:
            texto = f"Récord: {previo['puntos']} puntos" + ("  ·  ¡Todas bien!" if previo.get("superado") else "")
            etiqueta(t, texto, "subtitulo", fg=COLOR_LEGENDARIO).pack(anchor="w", pady=(px(12), px(0)))
        normal = self.app.perfil["relampago"].get(self.etapa["id"])
        if normal and not normal.get("por_salto"):
            etiqueta(t, f"Reto relámpago: {normal['mejor']} puntos  {'★' * normal['estrellas']}"
                     f"{'☆' * (3 - normal['estrellas'])}", "normal", fg=C["suave"]).pack(anchor="w", pady=(px(4), px(0)))
        fila = tk.Frame(t, bg=C["tarjeta"])
        fila.pack(anchor="w", pady=(px(18), px(0)))
        Boton(fila, "¡Acepto el reto!", self._cuenta_atras, color=COLOR_LEGENDARIO, padx=px(30)).pack(side="left")
        Boton(fila, "Reto relámpago", lambda: self.app.ir_relampago(self.etapa), color=C["naranja"],
              padx=px(20)).pack(side="left", padx=px(12))

    def _cuenta_atras(self, n=3):
        self.estado = "cuenta"
        self._limpiar()
        etiqueta(self.zona, "¡Prepárate!", "titulo", fg=C["suave"]).pack(pady=(px(60), px(10)))
        tk.Label(self.zona, text=str(n), font=(F["_familia"], px(90), "bold"), fg=C["naranja"],
                 bg=C["fondo"]).pack()
        if n > 1:
            self._programar(650, lambda: self._cuenta_atras(n - 1))
        else:
            self._programar(650, self._siguiente)

    # ── preguntas ────────────────────────────────────────────────────────
    def _siguiente(self):
        self.i += 1
        if self.i >= len(self.items):
            self._terminar_legendario() if self.legendario else self._terminar()
            return
        self.estado = "pregunta"
        it = self.items[self.i]
        self._limpiar()
        self._actualizar_marcador()

        arriba = tk.Frame(self.zona, bg=C["fondo"])
        arriba.pack(fill="x")
        etiqueta(arriba, f"Pregunta {self.i + 1} de {len(self.items)}", "negrita", fg=C["suave"]).pack(side="left")
        acento = COLOR_LEGENDARIO if self.legendario else C["naranja"]
        combo = f"¡Combo x{self.combo}!" if self.combo >= 2 else ""
        self.lbl_combo = etiqueta(arriba, combo, "negrita", fg=acento)
        self.lbl_combo.pack(side="right")
        tiempo = tk.Frame(self.zona, bg=C["fondo"])
        tiempo.pack(fill="x", pady=(px(8), px(14)))
        self.lbl_seg = etiqueta(tiempo, "", "titulo", fg=C["exito"], width=3)
        self.lbl_seg.pack(side="right")
        self.barra = BarraProgreso(tiempo, alto=18, color=C["exito"], ancho=560)
        self.barra.pack(side="left", fill="x", expand=True, padx=(px(0), px(10)))

        etiqueta(self.zona, it["pregunta"], "titulo").pack(anchor="w")
        if it.get("codigo"):
            bloque_codigo(self.zona, it["codigo"]).pack(anchor="w", pady=px(10))
        fila = tk.Frame(self.zona, bg=C["fondo"])
        fila.pack(anchor="w", pady=(px(8), px(0)))
        self.entrada = tk.Entry(fila, font=F["subtitulo"], width=18, bd=0, highlightthickness=3,
                                highlightbackground=C["borde"], highlightcolor=acento,
                                bg=C["tarjeta"], fg=C["texto"], insertbackground=C["texto"])
        self.entrada.pack(side="left", ipady=px(8))
        Boton(fila, "Responder", self.al_enter, color=acento).pack(side="left", padx=px(10))
        self.resultado = etiqueta(self.zona, "", "subtitulo")
        self.resultado.pack(anchor="w", pady=(px(14), px(0)))
        self.entrada.focus_set()

        self.segundos = LEGENDARIO_SEGUNDOS if self.legendario else it["segundos"]
        self.limite = time.monotonic() + self.segundos
        self._tic()

    def _actualizar_marcador(self):
        self.lbl_puntos.configure(text=f"{self.puntos} puntos",
                                  fg=COLOR_LEGENDARIO if self.legendario else C["naranja"])

    def _tic(self):
        restante = self.limite - time.monotonic()
        if restante <= 0:
            self._responder(agotado=True)
            return
        frac = restante / self.segundos
        color = C["exito"] if frac > 0.5 else C["naranja"] if frac > 0.25 else C["error"]
        self.barra.color = color
        self.barra.poner(frac)
        self.lbl_seg.configure(text=str(int(restante) + 1), fg=color)
        self._programar(self._intervalo, self._tic)

    def _responder(self, agotado=False):
        self._cancelar()
        self.estado = "resultado"
        it = self.items[self.i]
        restante = max(0, self.limite - time.monotonic())
        dada = _normalizar_respuesta(self.entrada.get())
        bien = (not agotado and bool(dada)
                and any(comparar(dada, _normalizar_respuesta(r))[0] for r in it["respuestas"]))
        self.entrada.configure(state="disabled", disabledforeground=C["texto"],
                               disabledbackground=C["exito_claro"] if bien else C["error_claro"])
        sonido.reproducir("correcto" if bien else "incorrecto")
        if bien:
            self.combo += 1
            self.aciertos += 1
            ganados = PUNTOS_ACIERTO + int(restante) + (BONUS_COMBO if self.combo >= 3 else 0)
            if self.legendario:
                ganados *= 2   # el legendario vale el doble
            self.puntos += ganados
            extra = f"  ¡Combo x{self.combo}!" if self.combo >= 3 else ""
            self.resultado.configure(text=f"¡Correcto! +{ganados}{extra}", fg=C["exito"])
        else:
            self.combo = 0
            motivo = "Tiempo agotado." if agotado else "Incorrecto."
            self.resultado.configure(text=f"{motivo}  Respuesta: {it['respuestas'][0]}", fg=C["error"])
            self.fallos.append(it)
        self.lbl_combo.configure(text="")
        self._actualizar_marcador()
        self._programar(PAUSA_BIEN if bien else PAUSA_MAL, self._siguiente)

    def al_enter(self):
        if self.estado == "intro":
            self._cuenta_atras()
        elif self.estado == "pregunta":
            if self.entrada.get().strip():
                self._responder()
        elif self.estado == "resultado":
            self._cancelar()
            self._siguiente()  # saltar la pausa
        elif self.estado == "fin_legendario":
            self.app.ir_relampago(self.etapa, legendario=True)

    # ── final ────────────────────────────────────────────────────────────
    def _terminar(self):
        self.estado = "fin"
        p = self.app.perfil
        total = len(self.items)
        estrellas = progreso.estrellas_relampago(self.aciertos, total)
        reg = p["relampago"].get(self.etapa["id"])
        primera = reg is None
        record = primera or self.puntos > reg["mejor"]
        reg = reg or {"mejor": 0, "estrellas": 0, "veces": 0}
        reg.update(mejor=max(reg["mejor"], self.puntos), estrellas=max(reg["estrellas"], estrellas),
                   veces=reg["veces"] + 1)
        reg.pop("por_salto", None)   # ya lo jugó de verdad: se abre el reto legendario
        p["relampago"][self.etapa["id"]] = reg
        if estrellas == 3:
            p["stats"]["rapidas"] += 1  # cuenta para el logro «Rayo Veloz»
        nivel_antes = progreso.nivel_xp(p["xp"])[0]
        xp = self.puntos // 4 + (20 if primera else 0)
        progreso.sumar_xp(p, xp)
        datos = {"proyecto": False, "relampago": True, "etapa": self.etapa, "xp": xp,
                 "tiempo": time.monotonic() - self.inicio, "errores": len(self.fallos),
                 "puntos": self.puntos, "aciertos": self.aciertos, "total": total,
                 "estrellas": estrellas, "record": record and not primera, "mejor": reg["mejor"],
                 "fallos": self.fallos, "racha_subio": progreso.registrar_dia(p),
                 "nuevos_logros": logros.evaluar(p)}
        nivel_despues = progreso.nivel_xp(p["xp"])[0]
        datos["nivel_nuevo"] = nivel_despues if nivel_despues > nivel_antes else None
        self.app.guardar()
        self.app.mostrar(PantallaResultado, datos)

    def _terminar_legendario(self):
        """Fin del reto legendario: puntos, récord y XP (todas bien: XP extra la primera vez)."""
        self._cancelar()
        self.estado = "fin_legendario"
        p = self.app.perfil
        total = len(self.items)
        perfecto = self.aciertos == total
        registros = p.setdefault("legendario", {})
        reg = registros.get(self.etapa["id"]) or {}
        record = self.puntos > reg.get("puntos", -1)
        primera_vez_perfecto = perfecto and not reg.get("superado")
        reg = {"puntos": max(reg.get("puntos", 0), self.puntos), "veces": reg.get("veces", 0) + 1,
               "superado": reg.get("superado", False) or perfecto}
        registros[self.etapa["id"]] = reg
        xp = self.puntos // 4 + (XP_LEGENDARIO_PERFECTO if primera_vez_perfecto else 0)
        progreso.sumar_xp(p, xp)
        progreso.registrar_dia(p)
        logros.evaluar(p)
        self.app.guardar()
        sonido.reproducir("celebracion")

        self._limpiar()
        t = Tarjeta(self.zona, padding=30)
        t.pack()
        etiqueta(t, "¡LEGENDARIO!" if perfecto else "Reto legendario terminado", "enorme",
                 fg=COLOR_LEGENDARIO).pack()
        etiqueta(t, f"{self.aciertos} de {total} correctas" + (" · sin un solo error" if perfecto else ""),
                 "subtitulo").pack(pady=px(6))
        etiqueta(t, f"{self.puntos} puntos", "enorme", fg=C["naranja"]).pack()
        if record:
            etiqueta(t, "¡Nuevo récord!", "subtitulo", fg=C["naranja"]).pack()
        else:
            etiqueta(t, f"Récord: {reg['puntos']} puntos", "normal", fg=C["suave"]).pack()
        etiqueta(t, f"+{xp} XP", "titulo", fg=C["exito"]).pack(pady=px(10))
        fila = tk.Frame(t, bg=C["tarjeta"])
        fila.pack(pady=(px(8), px(0)))
        Boton(fila, "Intentar de nuevo", lambda: self.app.ir_relampago(self.etapa, legendario=True),
              color=COLOR_LEGENDARIO, padx=px(20)).pack(side="left", padx=px(6))
        Boton(fila, "Volver al inicio", self.app.ir_inicio, color=C["primario"], padx=px(20)).pack(side="left", padx=px(6))
