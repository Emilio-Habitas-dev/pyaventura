"""Motor de lecciones y exámenes, y pantalla de resultados."""
import random
import re
import time
import tkinter as tk
from tkinter import messagebox

from .. import certificado, logros, progreso, sonido
from ..config import APP_NOMBRE, C, NOTA_APROBAR_PROYECTO, NOTA_SALTAR_ETAPA, SEGUNDOS_LECCION_RAPIDA
from ..contenido import ETAPAS, SECCIONES, etapa_de_seccion, secciones_de
from ..ejecutor import (comparar, comprobar, ejecutar, en_segundo_plano, mismo_resultado,
                        nota_tolerancia)
from ..pistas import estructura, idea
from ..sprite import SpriteRacha
from .explicacion import ventana_explicacion
from .pasoapaso import ventana_pasos
from .texto_rico import TextoCodigo
from ..tortuga import PARECIDO_MINIMO, dibujar, similitud
from .widgets import (F, BarraProgreso, Boton, Consola, Desplazable, EditorCodigo, Tarjeta,
                      atajos_editor, ayuda, bloque_codigo, boton_borrar, boton_suave, dibujar_medalla, etiqueta,
                      mezclar, px)

# Al equivocarse: frases que animan en vez de «Todavía no».
REINTENTO = ["La salida no coincide"]
FALLO = ["No era esa"]

ANIMOS = ["¡Excelente!", "¡Muy bien!", "¡Genial!", "¡Eso es!", "¡Increíble!", "¡Lo lograste!"]
ANCHO_TEXTO = 700

# Puntaje de cada parte de un proyecto: empieza en 100 y baja con las ayudas.
PUNTOS_PARTE, CASTIGO_FALLO, CASTIGO_PISTA, MINIMO_PARTE, CON_SOLUCION = 100, 10, 10, 50, 30


def _normalizar_respuesta(s):
    s = re.sub(r"\s+", " ", s.strip()).replace('"', "'")
    if len(s) >= 2 and s[0] == s[-1] == "'" and "'" not in s[1:-1]:
        s = s[1:-1]  # aceptar la respuesta escrita entre comillas
    return s


def _formato_tiempo(seg):
    seg = int(seg)
    return f"{seg // 60}:{seg % 60:02d}"


class PantallaLeccion(tk.Frame):
    def __init__(self, app, etapa, leccion, proyecto=False, salto=None, desafio=None, reanudar=None):
        super().__init__(app, bg=C["fondo"])
        self.app, self.etapa, self.leccion, self.proyecto = app, etapa, leccion, proyecto
        self.desafio = desafio  # desafío del día (un solo problema de razonamiento)
        self.salto = salto      # examen para saltar etapas: {"etapas": [...], "preguntas": [...]}
        self.examen = salto is not None
        self.puntos = 0
        if desafio:
            self.items = [desafio]
        elif self.examen:
            numeros = [str(e["numero"]) for e in salto["etapas"]]
            nombres = numeros[0] if len(numeros) == 1 else ", ".join(numeros[:-1]) + " y " + numeros[-1]
            plural = "s" if len(salto["etapas"]) > 1 else ""
            intro = {"tipo": "info", "titulo": f"Secci{'ones' if plural else 'ón'} {nombres}", "codigo": None,
                     "entrada": "", "es_examen": True,
                     "texto": f"{len(salto['preguntas'])} preguntas. Aprobado: "
                              f"{round(NOTA_SALTAR_ETAPA * 100)} %.\n"
                              "Programas: 3 intentos. Sin pistas."}
            self.items = [intro] + list(salto["preguntas"])
        elif proyecto:
            datos = etapa["proyecto"]
            intro = {"tipo": "info", "titulo": datos["titulo"], "codigo": None, "entrada": "",
                     "es_proyecto": True,
                     "texto": datos["historia"] + f"\n\n{len(datos['hitos'])} partes; cada una amplía el código "
                              "de la anterior. Fallos y pistas restan puntos. Aprobado: "
                              f"{round(NOTA_APROBAR_PROYECTO * 100)} %."}
            self.items = [intro] + list(datos["hitos"])
        else:
            self.items = list(leccion["pasos"])
        self.codigo_previo = None   # proyecto: el código de la parte anterior pasa a la siguiente
        self.puntos_partes = []
        self.total = len(self.items)
        self.cola = list(range(self.total))
        self.hechos = 0
        self.errores = 0
        self.fallados = set()
        self.anteriores = {}     # índice -> lo que respondió mal (para mostrarlo al repetir)
        self.razon_ok = 0
        self.codigo_ok = 0
        self.inicio = time.monotonic()
        self.modo = "responder"
        self.actual = None
        self._reloj = None
        # Las lecciones y los proyectos se pueden dejar a medias y continuar después;
        # los exámenes de salto y el desafío del día no (cambiaría la nota).
        self.guardable = not (self.examen or self.desafio)
        self._codigo_reanudar = None
        if reanudar:
            self._reanudar(reanudar)
        self._construir()
        self._siguiente()
        if reanudar:
            self._pie("neutro", "Continúas donde lo dejaste.")
        self._tic()

    # ── guardar a medias y continuar ─────────────────────────────────────
    def _estado(self):
        """Lo necesario para continuar la lección más tarde desde esta misma pregunta."""
        # Si la pregunta actual ya se respondió (o volvió a la cola tras un error), no se repite.
        respondida = self.modo == "continuar" and self.actual["tipo"] != "info"
        estado = {"seccion": self.etapa["id"], "leccion": self.leccion["id"] if self.leccion else None,
                  "proyecto": self.proyecto, "cola": ([] if respondida else [self.indice]) + self.cola,
                  "hechos": self.hechos, "errores": self.errores, "fallados": sorted(self.fallados),
                  "anteriores": {str(k): v for k, v in self.anteriores.items()},
                  "razon_ok": self.razon_ok, "codigo_ok": self.codigo_ok,
                  "tiempo": round(time.monotonic() - self.inicio), "puntos_partes": self.puntos_partes,
                  "codigo_previo": self.codigo_previo}
        if not respondida and self.actual["tipo"] in ("programa", "dibujo"):
            estado["codigo"] = self.editor.obtener()
        return estado

    def _guardar_estado(self, manual=False):
        """manual: con «Guardar y salir» (se guarda aunque el guardado automático esté apagado)."""
        p = self.app.perfil
        if not self.guardable or not (manual or p["ajustes"].get("guardar_leccion", True)):
            return
        p["leccion_en_curso"] = dict(self._estado(), manual=manual)
        progreso.guardar(p)

    def _olvidar_estado(self):
        if self.guardable and self.app.perfil.get("leccion_en_curso"):
            self.app.perfil["leccion_en_curso"] = None
            progreso.guardar(self.app.perfil)

    def _reanudar(self, e):
        validos = [i for i in e["cola"] if 0 <= i < self.total]
        if not validos:
            return
        self.cola = validos
        self.hechos, self.errores = e["hechos"], e["errores"]
        self.fallados = set(e["fallados"])
        self.anteriores = {int(k): v for k, v in e["anteriores"].items()}
        self.razon_ok, self.codigo_ok = e["razon_ok"], e["codigo_ok"]
        self.puntos_partes, self.codigo_previo = e["puntos_partes"], e["codigo_previo"]
        self.inicio = time.monotonic() - e["tiempo"]
        self._codigo_reanudar = e.get("codigo")

    def _guardar_y_salir(self):
        self._guardar_estado(manual=True)
        self.app._cerrar()

    def al_salir(self):
        """La app se cierra (con la X de la ventana): se guarda la pregunta actual."""
        if self.actual is not None:
            self._guardar_estado()

    # ── estructura ───────────────────────────────────────────────────────
    def _construir(self):
        cab = tk.Frame(self, bg=C["fondo"], padx=px(18), pady=px(10))
        cab.pack(fill="x")
        cerrar = etiqueta(cab, "✕", "subtitulo", fg=C["suave"], cursor="hand2")
        cerrar.pack(side="left")
        cerrar.bind("<Button-1>", lambda e=None: self._salir())
        if self.guardable:
            boton_suave(cab, "Guardar y salir", self._guardar_y_salir, fuente=F["peque_negrita"],
                        padx=px(10), pady=px(4)).pack(side="left", padx=(px(12), px(0)))
        self.reloj = etiqueta(cab, "0:00", "negrita", fg=C["suave"])
        self.reloj.pack(side="right")
        self.barra = BarraProgreso(cab, alto=16, color=self.etapa["color"])
        self.barra.pack(side="left", fill="x", expand=True, padx=px(16))
        if self.desafio:
            titulo = f"Desafío del día · {progreso.fecha_bonita(progreso.date.today()).capitalize()}"
        elif self.examen:
            numeros = [e["numero"] for e in self.salto["etapas"]]
            titulo = (f"Examen de salto · Sección {numeros[0]}" if len(numeros) == 1
                      else f"Examen de salto · Secciones {numeros[0]} a {numeros[-1]}")
        elif self.proyecto:
            titulo = f"Proyecto final · Sección {self.etapa['numero']}: {self.etapa['proyecto']['titulo']}"
        else:
            titulo = f"Sección {self.etapa['numero']} · {self.leccion['titulo']}"
        etiqueta(self, titulo, "peque_negrita", fg=self.etapa["color"]).pack()

        self.pie = tk.Frame(self, bg=C["tarjeta"], highlightbackground=C["borde"], highlightthickness=1,
                            padx=px(24), pady=px(14))
        self.pie.pack(side="bottom", fill="x")
        self.pie_textos = tk.Frame(self.pie, bg=C["tarjeta"])
        self.pie_textos.pack(side="left", fill="x", expand=True)
        self.pie_titulo = etiqueta(self.pie_textos, "", "subtitulo", bg=C["tarjeta"])
        self.pie_titulo.pack(anchor="w")
        self.pie_comp = tk.Frame(self.pie_textos, bg=C["tarjeta"])  # «tu programa» vs «debía»
        self.pie_msg = tk.Label(self.pie_textos, text="", font=F["normal"], bg=C["tarjeta"], fg=C["texto"],
                                justify="left", anchor="w", wraplength=px(ANCHO_TEXTO))
        self.pie_msg.pack(anchor="w", fill="x")
        self.boton = Boton(self.pie, "Comprobar", self._accion, color=C["exito"], padx=px(28), pady=px(11))
        self.boton.pack(side="right", anchor="center")
        self.btn_explicar = boton_suave(self.pie, "¿Por qué? Explicación detallada", self._explicar,
                                        fuente=F["peque_negrita"], padx=px(12), pady=px(8))
        self._fallo = None

        self.cuerpo = Desplazable(self)
        self.cuerpo.pack(fill="both", expand=True)

    def _pie(self, estado, titulo="", mensaje="", comparacion=None, codigo=None):
        """comparacion: (encabezado, lo que mostró el programa, lo que debía mostrar).
        codigo: un bloque de código para mostrar (p. ej. la estructura de una pista)."""
        bg = {"neutro": C["tarjeta"], "bien": C["exito_claro"], "mal": C["calido_fondo"]}[estado]
        fg = {"neutro": C["texto"], "bien": C["exito_texto"], "mal": C["calido_texto"]}[estado]
        for w in (self.pie, self.pie_textos, self.pie_titulo, self.pie_msg, self.pie_comp):
            w.configure(bg=bg)
        self.pie_titulo.configure(text=titulo, fg=fg)
        self.pie_msg.configure(text=mensaje, fg=fg if estado != "neutro" else C["suave"])
        self.pie_msg.configure(wraplength=max(px(300), self.winfo_width() - px(260)))
        for w in self.pie_comp.winfo_children():
            w.destroy()
        if comparacion:
            encabezado, obtenido, esperado = comparacion
            etiqueta(self.pie_comp, encabezado, "peque", fg=fg, bg=bg).grid(
                row=0, column=0, columnspan=2, sticky="w", pady=(px(2), px(4)))
            for col, (rotulo, texto, borde) in enumerate((("Tu programa mostró", obtenido, C["borde"]),
                                                          ("Debía mostrar", esperado, C["exito"]))):
                caja = tk.Frame(self.pie_comp, bg=bg)
                caja.grid(row=1, column=col, sticky="nw", padx=(px(0), px(14)))
                etiqueta(caja, rotulo, "peque_negrita", fg=fg, bg=bg).pack(anchor="w")
                lineas = texto.split("\n")
                if len(lineas) > 6:
                    texto = "\n".join(lineas[:6] + ["..."])
                tk.Label(caja, text=texto, font=F["mono"], bg=C["tarjeta"], fg=C["texto"], justify="left",
                         anchor="w", padx=px(12), pady=px(6), highlightthickness=2,
                         highlightbackground=borde).pack(anchor="w", fill="x")
            self.pie_comp.pack(anchor="w", pady=(px(4), px(6)), before=self.pie_msg)
        elif codigo:
            tk.Label(self.pie_comp, text=codigo, font=F["mono_peque"], bg=C["codigo_fondo"], fg=C["codigo_texto"],
                     justify="left", anchor="w", padx=px(12), pady=px(8)).pack(anchor="w")
            self.pie_comp.pack(anchor="w", pady=(px(4), px(6)), after=self.pie_msg)
        else:
            self.pie_comp.pack_forget()
        if estado == "mal" and self._fallo:
            self.btn_explicar.pack(side="right", anchor="center", padx=(px(0), px(12)), before=self.boton)
        else:
            self.btn_explicar.pack_forget()

    def _explicar(self):
        fallo = self._fallo
        if not fallo:
            return
        cerrado = self.modo == "continuar"   # la pregunta ya terminó (sin más intentos)
        puede = fallo["tipo"] != "programa" or not self.examen or cerrado
        ventana_explicacion(self, fallo, al_ver_solucion=None if cerrado else self._solucion,
                            puede_solucion=puede)

    def _tic(self):
        self.reloj.configure(text=_formato_tiempo(time.monotonic() - self.inicio))
        self._reloj = self.after(1000, self._tic)

    def destroy(self):
        if self._reloj:
            self.after_cancel(self._reloj)
        super().destroy()

    def _salir(self):
        if messagebox.askyesno(APP_NOMBRE, "¿Salir? Se pierde el avance.",
                               parent=self):
            self._olvidar_estado()
            self.app.ir_inicio()

    # ── flujo ────────────────────────────────────────────────────────────
    def _siguiente(self):
        if not self.cola:
            self._terminar()
            return
        self.indice = self.cola.pop(0)
        self.actual = self.items[self.indice]
        self.intentos = 0
        self.vio_solucion = False
        self.uso_pista = False
        self.nivel_pista = 0
        self._fallo = None
        self.respuesta = None
        self.barra.poner(self.hechos / self.total)
        for w in self.cuerpo.interior.winfo_children():
            w.destroy()
        self.cuerpo.arriba()
        self.zona = tk.Frame(self.cuerpo.interior, bg=C["fondo"])
        self.zona.pack(pady=px(18), padx=px(24))
        self._pie("neutro")
        if self.indice in self.fallados:
            self._aviso_error_anterior()
        getattr(self, "_paso_" + self.actual["tipo"])(self.actual)
        if self._codigo_reanudar is not None and self.actual["tipo"] in ("programa", "dibujo"):
            self.editor.poner(self._codigo_reanudar)
        self._codigo_reanudar = None
        self._guardar_estado()   # al empezar cada pregunta

    def _aviso_error_anterior(self):
        """La pregunta vuelve después de un error: se marca y se recuerda qué respondió."""
        fila = tk.Frame(self.zona, bg=C["fondo"])
        fila.pack(anchor="w", fill="x", pady=(px(0), px(10)))
        tk.Label(fila, text="  ↻ ERROR ANTERIOR  ", font=F["peque_negrita"], bg=C["calido_fondo"],
                 fg=C["calido_texto"]).pack(side="left", anchor="n")
        dada = self.anteriores.get(self.indice)
        if not dada:
            return
        if "\n" in dada or self.actual.get("opciones_codigo"):
            etiqueta(fila, "Antes respondiste:", "peque", fg=C["suave"]).pack(
                side="left", anchor="n", padx=(px(10), px(6)))
            bloque_codigo(fila, dada, F["mono_peque"]).pack(side="left", anchor="n")
        else:
            etiqueta(fila, f"Antes respondiste: {dada}", "peque", fg=C["suave"]).pack(
                side="left", anchor="n", padx=(px(10), px(0)))

    def _modo_responder(self, habilitado):
        self.modo = "responder"
        self.boton.cambiar("Comprobar", C["exito"])
        self.boton.activar(habilitado)

    def _modo_continuar(self, color=None):
        color = color or C["exito"]
        self.modo = "continuar"
        self.boton.cambiar("Continuar", color)
        self.boton.activar(True)

    def _modo_entendido(self):
        """Tras un error en un programa o dibujo: el botón cierra el aviso. Si el estudiante
        cambia el código, el aviso queda a la vista y el botón vuelve a ser «Comprobar»."""
        self.modo = "entendido"
        self.boton.cambiar("Entendido", C["naranja"])
        self.boton.activar(True)

    def _al_editar(self, _e=None):
        if self.modo == "entendido":
            self._modo_responder(True)

    def _accion(self):
        if self.modo == "entendido":
            self._pie("neutro")
            self._modo_responder(True)
            return
        if self.modo == "continuar":
            if self.actual["tipo"] == "info":
                self.hechos += 1
            self._siguiente()
        else:
            getattr(self, "_comprobar_" + self.actual["tipo"])()

    def al_enter(self):
        if self.boton.activo:
            self._accion()

    def _registrar(self, correcto, titulo=None, mensaje=""):
        item = self.actual
        sonido.reproducir("correcto" if correcto else "incorrecto")
        if correcto:
            primera = self.indice not in self.fallados
            self.hechos += 1
            if self.examen:
                self.puntos += 1
            if item.get("razon") and not self.vio_solucion:
                self.razon_ok += 1
            if item["tipo"] in ("programa", "dibujo") and not self.vio_solucion:
                self.codigo_ok += 1
            self._fallo = None
            self._pie("bien", titulo or random.choice(ANIMOS), mensaje)
            self._modo_continuar(C["exito"])
        else:
            self.errores += 1
            self.fallados.add(self.indice)
            if self._fallo and self._fallo["tipo"] in ("opcion", "escribir"):
                self.anteriores[self.indice] = self._fallo["dada"]
            if self.examen:
                self.hechos += 1  # en el examen cada pregunta se responde una sola vez
            else:
                self.cola.append(self.indice)  # volverá a salir al final
                mensaje += "\n(Vuelve al final.)"
            self._pie("mal", titulo or random.choice(FALLO), mensaje)
            self._modo_continuar(C["naranja"])

    # ── encabezados comunes ──────────────────────────────────────────────
    def _enunciado(self, texto, item):
        if item.get("razon"):
            tk.Label(self.zona, text="  PROBLEMA DE RAZONAMIENTO  ", font=F["peque_negrita"],
                     bg=C["amarillo"], fg=C["texto"]).pack(anchor="w", pady=(px(0), px(8)))
        TextoCodigo(self.zona, texto, codigo=item.get("codigo"), fuente="subtitulo",
                    ancho_px=ANCHO_TEXTO).pack(anchor="w", fill="x")
        if item.get("codigo"):
            bloque_codigo(self.zona, item["codigo"]).pack(anchor="w", pady=px(12))
        if item.get("entrada") and item["tipo"] != "info":
            etiqueta(self.zona, "Entrada: " + item["entrada"].replace("\n", ", "),
                     "peque", fg=C["suave"]).pack(anchor="w")

    # ── tarjeta de teoría ────────────────────────────────────────────────
    def _paso_info(self, item):
        t = Tarjeta(self.zona, padding=22)
        t.pack(fill="x")
        tk.Label(t, text="  PROYECTO FINAL  " if item.get("es_proyecto")
                 else "  EXAMEN DE SALTO  " if item.get("es_examen") else "  APRENDE  ",
                 font=F["peque_negrita"], bg=self.etapa["color"],
                 fg="#FFFFFF").pack(anchor="w", pady=(px(0), px(8)))
        etiqueta(t, item["titulo"], "titulo").pack(anchor="w")
        TextoCodigo(t, item["texto"], codigo=item["codigo"], ancho_px=ANCHO_TEXTO - 40,
                    bg=C["tarjeta"]).pack(anchor="w", fill="x", pady=px(8))
        if item["codigo"]:
            bloque_codigo(t, item["codigo"]).pack(anchor="w", pady=(px(4), px(8)))
            consola = Consola(t, alto=4)

            def correr():
                ejecutar_btn.activar(False)
                consola.pack(fill="x", pady=(px(6), px(0)))
                consola.mostrar([("Ejecutando...", "info")])

                def listo(res):
                    if not ejecutar_btn.winfo_exists():
                        return
                    ejecutar_btn.activar(True)
                    partes = []
                    if item["entrada"]:
                        partes.append((f"(la persona escribió: {item['entrada'].replace(chr(10), ', ')})\n", "info"))
                    partes.append((res.salida or "", None))
                    if not res.ok:
                        partes.append(("\n" + res.mensaje_error(), "error"))
                    consola.mostrar(partes)

                en_segundo_plano(self, ejecutar, listo, item["codigo"], item["entrada"])

            fila_ej = tk.Frame(t, bg=C["tarjeta"])
            fila_ej.pack(anchor="w")
            ejecutar_btn = boton_suave(fila_ej, "▶  Ejecutar ejemplo", correr, fuente=F["peque_negrita"])
            ejecutar_btn.pack(side="left")
            boton_suave(fila_ej, "Paso a paso", lambda: ventana_pasos(self, item["codigo"], item["entrada"]),
                        fuente=F["peque_negrita"]).pack(side="left", padx=px(6))
        self._modo_continuar(C["primario"])

    # ── opción múltiple ──────────────────────────────────────────────────
    def _paso_opcion(self, item):
        self._enunciado(item["pregunta"], item)
        self.opciones = []
        orden = list(range(len(item["opciones"])))
        random.shuffle(orden)
        caja = tk.Frame(self.zona, bg=C["fondo"])
        caja.pack(fill="x", pady=(px(10), px(0)))
        fuente = F["mono"] if item["opciones_codigo"] else F["normal"]
        for n, i in enumerate(orden):
            marco = tk.Frame(caja, bg=C["borde"], padx=px(2), pady=px(2), cursor="hand2")
            marco.pack(fill="x", pady=px(4))
            fila = tk.Frame(marco, bg=C["tarjeta"], padx=px(10), pady=px(8), cursor="hand2")
            fila.pack(fill="x")
            # El número es solo el atajo de teclado: va en una «tecla» aparte para que
            # no se confunda con la respuesta (sobre todo si las respuestas son números).
            tecla = tk.Label(fila, text=str(n + 1), font=F["peque_negrita"], bg=C["primario_claro"],
                             fg=C["primario"], width=2, padx=px(4), pady=px(2), cursor="hand2")
            tecla.pack(side="left", anchor="n", padx=(px(0), px(14)), pady=(px(2), px(0)))
            lbl = tk.Label(fila, text=item["opciones"][i], font=fuente, bg=C["tarjeta"], fg=C["texto"],
                           anchor="w", justify="left", cursor="hand2")
            lbl.pack(side="left", fill="x", expand=True)
            for w in (marco, fila, tecla, lbl):
                w.bind("<Button-1>", lambda e=None, i=i: self._elegir(i))
            self.opciones.append((i, marco, (fila, lbl), tecla))
            self.bind_all(f"<Key-{n + 1}>", lambda e=None, i=i: self._tecla_opcion(e, i))
        teclas = [str(k) for k in range(1, len(orden) + 1)]
        teclas = ", ".join(teclas[:-1]) + " o " + teclas[-1]   # «1 o 2», «1, 2, 3 o 4»
        etiqueta(self.zona, f"Consejo: también puedes elegir con las teclas {teclas}.", "peque",
                 fg=C["suave"]).pack(anchor="w", pady=(px(6), px(0)))
        self._modo_responder(False)

    @staticmethod
    def _pintar_opcion(opcion, borde, fondo, tecla_bg, tecla_fg):
        _, marco, partes, tecla = opcion
        marco.configure(bg=borde)
        for w in partes:
            w.configure(bg=fondo)
        tecla.configure(bg=tecla_bg, fg=tecla_fg)

    def _tecla_opcion(self, e, i):
        if self.winfo_exists() and self.modo == "responder" and self.actual["tipo"] == "opcion" \
                and not isinstance(getattr(e, "widget", None), (tk.Entry, tk.Text)):
            self._elegir(i)

    def _elegir(self, i):
        if self.modo != "responder":
            return
        if self.respuesta != i:
            sonido.reproducir("clic")
        self.respuesta = i
        for op in self.opciones:
            if op[0] == i:
                self._pintar_opcion(op, C["primario"], C["primario_claro"], C["primario"], "#FFFFFF")
            else:
                self._pintar_opcion(op, C["borde"], C["tarjeta"], C["primario_claro"], C["primario"])
        self._modo_responder(True)

    def _comprobar_opcion(self):
        item = self.actual
        bien = self.respuesta == item["correcta"]
        for op in self.opciones:
            if op[0] == item["correcta"]:
                self._pintar_opcion(op, C["exito"], C["exito_claro"], C["exito"], "#FFFFFF")
            elif op[0] == self.respuesta:
                self._pintar_opcion(op, C["naranja"], C["calido_fondo"], C["naranja"], "#FFFFFF")
        # Al acertar no se explica lo que el estudiante ya demostró saber.
        msg = "" if bien else f"Respuesta correcta: {item['opciones'][item['correcta']]}\n{item['explicacion']}"
        if not bien:
            self._fallo = {"tipo": "opcion", "item": item, "dada": item["opciones"][self.respuesta],
                           "correcta": item["opciones"][item["correcta"]]}
        self._registrar(bien, mensaje=msg)

    # ── respuesta escrita ────────────────────────────────────────────────
    def _paso_escribir(self, item):
        self._enunciado(item["pregunta"], item)
        fila = tk.Frame(self.zona, bg=C["fondo"])
        fila.pack(anchor="w", pady=(px(12), px(0)))
        etiqueta(fila, "Tu respuesta:", "negrita").pack(side="left", padx=(px(0), px(10)))
        self.entrada = tk.Entry(fila, font=F["mono"], width=28, bd=0, highlightthickness=2,
                                highlightbackground=C["borde"], highlightcolor=C["primario"],
                                bg=C["tarjeta"], fg=C["texto"], insertbackground=C["texto"])
        self.entrada.pack(side="left", ipady=px(7))
        self.entrada.bind("<KeyRelease>", lambda e=None: self.modo == "responder" and
                          self._modo_responder(bool(self.entrada.get().strip())))
        self.entrada.focus_set()
        self._modo_responder(False)

    def _comprobar_escribir(self):
        item = self.actual
        dada = _normalizar_respuesta(self.entrada.get())
        bien, nota = False, ""
        for valida in item["respuestas"]:
            ok, usadas = comparar(dada, _normalizar_respuesta(valida))
            if ok and (not bien or not usadas):  # preferir la coincidencia exacta
                bien = True
                nota = nota_tolerancia(usadas, item["respuestas"][0]) + "\n" if usadas else ""
        evaluable = "contexto" in item or (item.get("codigo") and "___" in item["codigo"])
        if not bien and evaluable:
            # Lo que importa es el resultado: se ejecuta la respuesta y se compara
            # lo que produce con lo que produce la respuesta correcta.
            self.entrada.configure(state="disabled", disabledforeground=C["texto"])
            self.boton.activar(False)
            self.boton.cambiar("Comprobando...")
            en_segundo_plano(self, mismo_resultado,
                             lambda ok: self.winfo_exists() and self._cerrar_escribir(ok is True, dada, "", True),
                             item, self.entrada.get())
            return
        self._cerrar_escribir(bien, dada, nota)

    def _cerrar_escribir(self, bien, dada, nota, por_resultado=False):
        item = self.actual
        self.entrada.configure(state="disabled", disabledforeground=C["texto"],
                               disabledbackground=C["exito_claro"] if bien else C["calido_fondo"])
        # Al acertar no se explica lo que el estudiante ya demostró saber.
        msg = nota.strip()
        if bien and por_resultado:
            msg = f"Otra forma: {item['respuestas'][0]}"
        if not bien:
            msg = f"Respuesta correcta: {item['respuestas'][0]}\n{item['explicacion']}"
            if any(comparar(dada.lower(), _normalizar_respuesta(v).lower())[0] for v in item["respuestas"]):
                msg = "True, False y None van con mayúscula.\n" + msg
            self._fallo = {"tipo": "escribir", "item": item, "dada": self.entrada.get().strip(),
                           "correcta": item["respuestas"][0]}
        self._registrar(bien, mensaje=msg)

    # ── programa ─────────────────────────────────────────────────────────
    def _paso_programa(self, item):
        inicial = item["inicial"]
        if self.proyecto:
            parte = self.indice  # el índice 0 es la historia
            total = len(self.items) - 1
            tk.Label(self.zona, text=f"  PROYECTO · PARTE {parte} DE {total}  ", font=F["peque_negrita"],
                     bg=self.etapa["color"], fg="#FFFFFF").pack(anchor="w", pady=(px(0), px(6)))
            etiqueta(self.zona, item["titulo"], "titulo").pack(anchor="w", pady=(px(0), px(4)))
            if self.codigo_previo is not None:
                inicial = self.codigo_previo
                etiqueta(self.zona, "Código de la parte anterior cargado.",
                         "peque_negrita", fg=self.etapa["color"]).pack(anchor="w")
        elif self.desafio:
            tk.Label(self.zona, text="  DESAFÍO DEL DÍA  ", font=F["peque_negrita"], bg=C["naranja"],
                     fg="#FFFFFF").pack(anchor="w", pady=(px(0), px(6)))
            etiqueta(self.zona, item["titulo"], "titulo").pack(anchor="w")
            etiqueta(self.zona, "Pon a prueba tus conocimientos", "negrita", fg=C["naranja"]).pack(
                anchor="w", pady=(px(0), px(8)))
            self._enunciado_desafio(item)
        else:
            tk.Label(self.zona, text="  PROGRAMA  ", font=F["peque_negrita"], bg=C["primario"],
                     fg="#FFFFFF").pack(anchor="w", pady=(px(0), px(8)))
        if not self.desafio:          # el desafío ya lo armó arriba (con sus lecciones relacionadas)
            self._enunciado_desafio(item, relacionadas=False)
        self.editor = EditorCodigo(self.zona, inicial, alto=12 if self.proyecto else 8)
        self.editor.texto.configure(width=70)
        self.editor.texto.bind("<KeyRelease>", self._al_editar, add="+")
        self.editor.pack(fill="x", pady=(px(10), px(6)))

        herramientas = tk.Frame(self.zona, bg=C["fondo"])
        herramientas.pack(fill="x")
        self.btn_ejecutar = boton_suave(herramientas, "▶  Ejecutar", self._probar, fuente=F["peque_negrita"])
        self.btn_ejecutar.pack(side="left")
        btn_pasos = boton_suave(herramientas, "Paso a paso", self._paso_a_paso, fuente=F["peque_negrita"])
        btn_pasos.pack(side="left", padx=px(6))
        self.btn_pista = None
        if not self.examen:
            self.btn_pista = boton_suave(herramientas, "Pista (1 de 2)", self._pista, fuente=F["peque_negrita"])
            self.btn_pista.pack(side="left")
        self.btn_solucion = boton_suave(herramientas, "Ver solución", self._solucion, fuente=F["peque_negrita"])
        btn_borrar = boton_borrar(herramientas, self.editor, inicial)
        btn_borrar.pack(side="right")
        ayuda(self.btn_ejecutar, ("Prueba tu programa", "Ctrl+E"))
        ayuda(btn_pasos, ("Mira tu programa línea por línea", "Ctrl+P"))
        atajos_editor(self.editor, self.btn_ejecutar, btn_pasos, btn_borrar)
        entradas = [p["entrada"] for p in item["pruebas"] if p["entrada"]]
        self.caja_entrada = None
        if entradas:
            sub = tk.Frame(self.zona, bg=C["fondo"])
            sub.pack(fill="x", pady=(px(8), px(0)))
            etiqueta(sub, "Entrada para Ejecutar (una por línea):", "peque",
                     fg=C["suave"]).pack(anchor="w")
            self.caja_entrada = tk.Text(sub, height=min(5, entradas[0].count("\n") + 1), font=F["mono_peque"],
                                        bd=0, highlightthickness=1, highlightbackground=C["borde"],
                                        bg=C["tarjeta"], padx=px(8), pady=px(4), width=40)
            self.caja_entrada.insert("1.0", entradas[0])
            self.caja_entrada.pack(anchor="w")
        self.consola = Consola(self.zona, alto=5)
        self.consola.pack(fill="x", pady=(px(8), px(0)))
        self.consola.mostrar([("Salida", "info")])
        self.editor.enfocar()
        self._modo_responder(True)

    def _probar(self):
        entrada = self.caja_entrada.get("1.0", "end-1c") if self.caja_entrada else ""
        self.btn_ejecutar.activar(False)
        self.consola.mostrar([("Ejecutando...", "info")])

        def listo(res):
            if not self.btn_ejecutar.winfo_exists():
                return
            self.btn_ejecutar.activar(True)
            partes = [(res.salida or "(sin salida)", None if res.salida else "info")]
            if not res.ok:
                partes.append(("\n" + res.mensaje_error(), "error"))
            total = len(self.actual.get("pruebas", []))
            if total > 1:
                partes.append((f"\n— Comprobar usa {total} entradas distintas.", "info"))
            self.consola.mostrar(partes)

        en_segundo_plano(self, ejecutar, listo, self.editor.obtener(), entrada)

    # ── dibujo con la tortuga ────────────────────────────────────────────
    def _paso_dibujo(self, item):
        from .dibujo import LienzoTortuga
        tk.Label(self.zona, text="  DIBUJO  ", font=F["peque_negrita"], bg=C["naranja"],
                 fg="#FFFFFF").pack(anchor="w", pady=(px(0), px(8)))
        TextoCodigo(self.zona, item["enunciado"], ancho_px=ANCHO_TEXTO).pack(anchor="w", fill="x")
        cols = tk.Frame(self.zona, bg=C["fondo"])
        cols.pack(fill="x", pady=(px(10), px(0)))
        izq = tk.Frame(cols, bg=C["fondo"])
        izq.pack(side="left", anchor="n")
        self.editor = EditorCodigo(izq, item["inicial"], alto=12)
        self.editor.texto.configure(width=46)
        self.editor.texto.bind("<KeyRelease>", self._al_editar, add="+")
        self.editor.pack(fill="x")
        fila = tk.Frame(izq, bg=C["fondo"])
        fila.pack(fill="x", pady=(px(6), px(0)))
        self.btn_ejecutar = boton_suave(fila, "▶  Dibujar", self._dibujar_tortuga, fuente=F["peque_negrita"])
        self.btn_ejecutar.pack(side="left")
        if item["pista"]:
            boton_suave(fila, "Pista", lambda: self._pie("neutro", "Pista", item["pista"]),
                        fuente=F["peque_negrita"]).pack(side="left", padx=px(6))
        self.btn_solucion = boton_suave(fila, "Ver solución", self._solucion, fuente=F["peque_negrita"])
        btn_borrar = boton_borrar(fila, self.editor, item["inicial"])
        btn_borrar.pack(side="right")
        ayuda(self.btn_ejecutar, ("Dibuja con tu código", "Ctrl+E"))
        atajos_editor(self.editor, self.btn_ejecutar, None, btn_borrar)
        self.caja_entrada = None
        if item["entradas"][0]:
            self.caja_entrada = tk.Text(izq, height=2, width=24, font=F["mono_peque"], bd=0, highlightthickness=1,
                                        highlightbackground=C["borde"], bg=C["tarjeta"], fg=C["texto"])
            self.caja_entrada.insert("1.0", item["entradas"][0])
            self.caja_entrada.pack(anchor="w", pady=(px(6), px(0)))
        self.lienzo = LienzoTortuga(cols, lado=330, ligero=self.app.ligero)
        self.lienzo.pack(side="left", anchor="n", padx=(px(14), px(0)))
        self.objetivo = None

        def objetivo_listo(r):
            if self.winfo_exists() and self.actual is item and isinstance(r, tuple):
                self.objetivo = r[1]
                self.lienzo.mostrar(None, self.objetivo)

        en_segundo_plano(self, dibujar, objetivo_listo, item["solucion"], item["entradas"][0])
        etiqueta(self.zona, "En gris: la figura que hay que dibujar.", "peque", fg=C["suave"]).pack(anchor="w")
        self.editor.enfocar()
        self._modo_responder(True)

    def _dibujar_tortuga(self):
        entrada = self.caja_entrada.get("1.0", "end-1c") if self.caja_entrada else ""
        self.btn_ejecutar.activar(False)

        def listo(r):
            if not self.btn_ejecutar.winfo_exists() or not isinstance(r, tuple):
                return
            self.btn_ejecutar.activar(True)
            res, dib = r
            self.lienzo.mostrar(dib, self.objetivo)
            if not res.ok:
                self._pie("mal", "Python encontró un problema", res.mensaje_error())

        en_segundo_plano(self, dibujar, listo, self.editor.obtener(), entrada)

    def _comprobar_dibujo(self):
        item, codigo = self.actual, self.editor.obtener()
        self.boton.activar(False)
        self.boton.cambiar("Comprobando...")

        def trabajo():
            for entrada in item["entradas"]:
                res, dib = dibujar(codigo, entrada)
                _, obj = dibujar(item["solucion"], entrada)
                parecido = similitud(dib, obj) if res.ok else 0
                if not res.ok or parecido < PARECIDO_MINIMO:
                    return False, res, dib, obj, parecido
            return True, res, dib, obj, parecido

        def listo(r):
            if not self.winfo_exists() or self.actual is not item or not isinstance(r, tuple):
                return
            ok, res, dib, obj, parecido = r
            self.lienzo.mostrar(dib, obj)
            if ok:
                self._registrar(True, "¡Figura correcta!")
                return
            self.intentos += 1
            if self.indice not in self.fallados:
                self.fallados.add(self.indice)
                self.errores += 1
            if self.intentos >= 2 and not self.btn_solucion.winfo_ismapped():
                self.btn_solucion.pack(side="left", padx=px(6))
            sonido.reproducir("incorrecto")
            if not res.ok:
                self._pie("mal", "Python encontró un problema", res.mensaje_error())
            else:
                self._pie("mal", "La figura no coincide",
                          f"Se parece en un {round(parecido * 100)} %. En gris está la que hay que dibujar.")
            self._modo_entendido()

        en_segundo_plano(self, trabajo, listo)

    # ── desafío del día: Problema · Indicaciones · Salida esperada ───────
    def _enunciado_desafio(self, item, relacionadas=True):
        """Problema · Indicaciones · Salida esperada (en todos los ejercicios de programar)."""
        from .enunciado import indicaciones, leyenda, problema_widget, terminal
        def titulo(texto):
            etiqueta(self.zona, texto, "subtitulo", fg=C["primario"]).pack(anchor="w", pady=(px(10), px(4)))
        titulo("Problema")
        problema_widget(self.zona, item, ANCHO_TEXTO).pack(anchor="w", fill="x")
        titulo("Indicaciones")
        for texto in indicaciones(item):
            fila = tk.Frame(self.zona, bg=C["fondo"])
            fila.pack(anchor="w", fill="x")
            etiqueta(fila, "•", "negrita", fg=C["naranja"]).pack(side="left", anchor="n", padx=(px(4), px(8)))
            TextoCodigo(fila, texto, ancho_px=ANCHO_TEXTO - 30).pack(side="left", fill="x")
        titulo("Salida esperada")
        leyenda(self.zona, any(p["entrada"] for p in item["pruebas"])).pack(anchor="w", pady=(px(0), px(6)))
        terminal(self.zona, item["pruebas"]).pack(anchor="w", fill="x")
        if not relacionadas:
            return
        # Lecciones relacionadas (se despliegan con el botón).
        self._caja_relacionadas = tk.Frame(self.zona, bg=C["fondo"])
        boton_suave(self.zona, "📚  Lecciones relacionadas", self._ver_relacionadas,
                    fuente=F["peque_negrita"], padx=px(12), pady=px(6)).pack(anchor="w", pady=(px(10), px(0)))
        self._caja_relacionadas.pack(anchor="w", fill="x")

    def _ver_relacionadas(self):
        from .enunciado import relacionadas
        caja = self._caja_relacionadas
        if caja.winfo_children():          # el botón abre y cierra la lista
            for w in caja.winfo_children():
                w.destroy()
            # Un Frame sin hijos conserva su último tamaño: hay que encogerlo a mano.
            caja.configure(height=1)
            return
        lista = relacionadas(self.desafio, SECCIONES)
        if not lista:
            etiqueta(caja, "Este desafío mezcla temas de la sección; repasa sus lecciones.", "peque",
                     fg=C["suave"]).pack(anchor="w", pady=px(4))
            return
        etiqueta(caja, "Estas lecciones enseñan lo que necesitas:", "peque", fg=C["suave"]).pack(
            anchor="w", pady=(px(6), px(2)))
        for seccion, i_sec, i_lec, lec in lista:
            fila = Tarjeta(caja, padding=8)
            fila.pack(fill="x", pady=px(2))
            etiqueta(fila, f"Sección {seccion['numero']} · {lec['titulo']}", "negrita").pack(side="left")
            abierta = progreso.leccion_desbloqueada(self.app.perfil, SECCIONES, i_sec, i_lec)
            if progreso.leccion_completada(self.app.perfil, lec["id"]):
                etiqueta(fila, "✓ hecha", "peque_negrita", fg=C["exito"]).pack(side="left", padx=px(10))
            if abierta:
                boton_suave(fila, "Abrir", lambda s=seccion, l=lec: self._abrir_relacionada(s, l),
                            fuente=F["peque_negrita"], padx=px(10), pady=px(3)).pack(side="right")
            else:
                etiqueta(fila, "🔒 todavía bloqueada", "peque", fg=C["suave"]).pack(side="right")

    def _abrir_relacionada(self, seccion, leccion):
        if messagebox.askyesno(APP_NOMBRE, f"¿Dejar el desafío para ver «{leccion['titulo']}»?\n"
                               "Puedes volver al desafío desde el inicio.", parent=self):
            self.app.ir_leccion(seccion, leccion)

    def _paso_a_paso(self):
        entrada = self.caja_entrada.get("1.0", "end-1c") if self.caja_entrada else ""
        ventana_pasos(self, self.editor.obtener(), entrada, "Tu programa, paso a paso")

    def _pista(self):
        """Nivel 1: la idea. Nivel 2: la estructura. Después queda la solución."""
        self.uso_pista = True
        self.nivel_pista += 1
        extra = f"\n(−{CASTIGO_PISTA} puntos)" if self.proyecto else ""
        if self.nivel_pista == 1:
            self._pie("neutro", "Pista 1 de 2 · La idea", idea(self.actual) + extra)
            self.btn_pista.cambiar("Pista (2 de 2)")
        else:
            self._pie("neutro", "Pista 2 de 2 · La estructura",
                      "Completa las partes marcadas con «# ...»." + extra, codigo=estructura(self.actual))
            self.btn_pista.pack_forget()
            if not self.btn_solucion.winfo_ismapped():
                self.btn_solucion.pack(side="left", padx=px(6))

    def _puntos_parte(self):
        if self.vio_solucion:
            return CON_SOLUCION
        return max(MINIMO_PARTE, PUNTOS_PARTE - CASTIGO_FALLO * self.intentos
                   - CASTIGO_PISTA * self.nivel_pista)

    def _solucion(self):
        if self.vio_solucion:
            return
        self.vio_solucion = True
        if self.indice not in self.fallados:
            self.fallados.add(self.indice)
            self.errores += 1
        self.editor.poner(self.actual["solucion"])
        extra = (f" Esta parte queda en {CON_SOLUCION} puntos."
                 if self.proyecto else "")
        self._pie("neutro", "Solución", "Pulsa Comprobar para seguir." + extra)

    def _comprobar_programa(self):
        self.boton.activar(False)
        self.boton.cambiar("Comprobando...")
        codigo = self.editor.obtener()

        def listo(res):
            if not self.winfo_exists() or self.actual["tipo"] != "programa":
                return
            self.consola.mostrar([(res.salida or "(sin salida)", None if res.salida else "info")])
            if res.ok:
                mensaje = res.mensaje
                if self.proyecto:
                    puntos = self._puntos_parte()
                    self.puntos_partes.append(puntos)
                    self.codigo_previo = codigo
                    mensaje += f"\nPuntos: {puntos}/{PUNTOS_PARTE}."
                self._registrar(True, "¡Parte completada!" if self.proyecto else None, mensaje)
                return
            self.intentos += 1
            self._fallo = {"tipo": "programa", "item": self.actual, "res": res, "codigo": codigo}
            if self.examen and self.intentos >= 3:
                self.editor.poner(self.actual["solucion"])
                self._registrar(False, "Se acabaron los intentos",
                                "La solución está en el editor.")
                return
            if self.indice not in self.fallados:
                self.fallados.add(self.indice)
                self.errores += 1
            limite = 3 if (self.proyecto or self.desafio) else 2
            if not self.examen and self.intentos >= limite and not self.btn_solucion.winfo_ismapped():
                self.btn_solucion.pack(side="left", padx=px(6))
            extra = ""
            if self.examen:
                extra = f"\nIntentos restantes: {3 - self.intentos}"
            if self.proyecto:
                extra = f"\nPuntos posibles: {self._puntos_parte()}/{PUNTOS_PARTE}."
            sonido.reproducir("incorrecto")
            # «Ejecutar» usa solo los datos del cuadro; «Comprobar» usa varias pruebas.
            # Se copian al cuadro los datos de la prueba que falló para poder verla con Ejecutar.
            aviso = ""
            if res.tipo in ("salida", "error") and res.entrada_cruda and self.caja_entrada:
                self.caja_entrada.delete("1.0", "end")
                self.caja_entrada.insert("1.0", res.entrada_cruda)
                self.caja_entrada.configure(height=min(5, res.entrada_cruda.count("\n") + 1))
                aviso = "\nEsa entrada quedó cargada en Ejecutar."
            pasadas = (f"Pasaste {res.pasadas} de {res.total} pruebas · " if res.pasadas
                       else "")
            if res.tipo == "salida":
                encabezado = pasadas + f"falló la prueba {res.pasadas + 1}" + (
                    f", con los datos: {res.entrada}" if res.entrada else "")
                texto_idea = f"Idea: {res.sugerencia}" if res.sugerencia else ""
                self._pie("mal", random.choice(REINTENTO), texto_idea + aviso + extra,
                          (encabezado, res.obtenido, res.esperado))
            elif res.tipo == "error":
                donde = (f"{pasadas}con los datos: {res.entrada}\n" if res.entrada else "")
                self._pie("mal", "Python encontró un problema", donde + res.mensaje + aviso + extra)
            else:
                self._pie("mal", "Falta algo", res.mensaje + extra)
            self._modo_entendido()

        en_segundo_plano(self, comprobar, listo, self.actual, codigo)

    # ── final ────────────────────────────────────────────────────────────
    def _terminar(self):
        if self._reloj:
            self.after_cancel(self._reloj)
            self._reloj = None
        self._olvidar_estado()
        p = self.app.perfil
        tiempo = time.monotonic() - self.inicio
        nivel_antes = progreso.nivel_xp(p["xp"])[0]
        ejercicios = sum(1 for it in self.items if it["tipo"] != "info")
        datos = {"proyecto": self.proyecto, "etapa": self.etapa, "tiempo": tiempo, "errores": self.errores}

        if self.desafio:
            hoy = progreso.date.today().isoformat()
            primera = not progreso.desafio_completado(p)
            sin_ayuda = not self.fallados and not self.uso_pista and not self.vio_solucion
            xp = 0
            if primera:
                xp = 5 if self.vio_solucion else 30 + (10 if sin_ayuda else 0)
                p["desafios"][hoy] = {"id": self.desafio["id"], "completado": True, "sin_ayuda": sin_ayuda}
                p["stats"]["desafios"] = p["stats"].get("desafios", 0) + 1
            datos.update(desafio=True, primera=primera, sin_ayuda=sin_ayuda,
                         vio_solucion=self.vio_solucion, total_desafios=p["stats"]["desafios"])
        elif self.examen:
            nota = self.puntos / max(1, len(self.items) - 1)
            aprobado = nota >= NOTA_SALTAR_ETAPA
            xp = self.puntos * 5
            if aprobado:
                hoy = progreso.date.today().isoformat()
                for etapa in self.salto["etapas"]:
                    if not (progreso.proyecto_aprobado(p, etapa["id"]) or progreso.etapa_saltada(p, etapa["id"])):
                        p["saltos"][etapa["id"]] = {"fecha": hoy, "nota": round(nota, 2)}
                        progreso.aplicar_salto(p, etapa, nota)
                        xp += 30
                antes = set(p["diplomas"])
                self.app._entregar_diplomas_pendientes()
                nuevos = [g for g in ETAPAS if g["id"] in set(p["diplomas"]) - antes]
                if nuevos:
                    datos.update(diploma=p["diplomas"][nuevos[-1]["id"]], gran_etapa=nuevos[-1])
            datos.update(salto=True, nota=nota, aprobado=aprobado, puntos=self.puntos,
                         total=len(self.items) - 1, etapas=self.salto["etapas"])
        elif self.proyecto:
            nota = sum(self.puntos_partes) / (PUNTOS_PARTE * max(1, len(self.puntos_partes)))
            aprobado = nota >= NOTA_APROBAR_PROYECTO
            reg = p["examenes"].setdefault(self.etapa["id"], {"aprobado": False, "mejor_nota": 0})
            primera = aprobado and not reg["aprobado"]
            reg["aprobado"] = reg["aprobado"] or aprobado
            reg["mejor_nota"] = max(reg["mejor_nota"], nota)
            xp = sum(self.puntos_partes) // 5 + (50 if primera else 0)
            # Diploma: cuando TODAS las secciones de la etapa tienen su proyecto aprobado.
            gran_etapa = etapa_de_seccion(self.etapa)
            secs = secciones_de(gran_etapa)
            if aprobado and progreso.etapa_completa(p, secs):
                nota_media = progreso.nota_etapa(p, secs)
                previo = p["diplomas"].get(gran_etapa["id"])
                if previo is None or nota_media > previo["nota"]:
                    p["diplomas"][gran_etapa["id"]] = certificado.generar(p, gran_etapa, nota_media)
                    datos["diploma"] = p["diplomas"][gran_etapa["id"]]
                    if previo is None:
                        xp += 150
            datos.update(nota=nota, aprobado=aprobado, partes=self.puntos_partes, gran_etapa=gran_etapa,
                         hechas=len(progreso.secciones_aprobadas(p, secs)), total_secciones=len(secs))
        else:
            reg = p["lecciones"].setdefault(self.leccion["id"], {"completada": False, "veces": 0})
            repetida = reg["completada"]
            reg["completada"] = True
            reg["veces"] += 1
            reg["mejor_errores"] = min(reg.get("mejor_errores", 999), self.errores)
            reg["mejor_tiempo"] = round(min(reg.get("mejor_tiempo", 1e9), tiempo))
            primera_bien = ejercicios - len(self.fallados)
            xp = 10 + 3 * primera_bien + (10 if self.errores == 0 else 0)
            if repetida:
                xp //= 2
            if self.errores == 0:
                p["stats"]["perfectas"] += 1
            if tiempo < SEGUNDOS_LECCION_RAPIDA:
                p["stats"]["rapidas"] += 1
            datos.update(precision=primera_bien / max(1, ejercicios), repetida=repetida)

        p["stats"]["razonamiento"] += self.razon_ok
        p["stats"]["codigo"] += self.codigo_ok
        progreso.sumar_xp(p, xp)
        datos["xp"] = xp
        datos["racha_subio"] = progreso.registrar_dia(p)
        datos["nuevos_logros"] = logros.evaluar(p)
        nivel_despues = progreso.nivel_xp(p["xp"])[0]
        datos["nivel_nuevo"] = nivel_despues if nivel_despues > nivel_antes else None
        self.app.guardar()
        self.app.mostrar(PantallaResultado, datos)


class PantallaResultado(tk.Frame):
    def __init__(self, app, d):
        super().__init__(app, bg=C["fondo"])
        self.app, self.d = app, d
        cuerpo = Desplazable(self)
        cuerpo.pack(fill="both", expand=True)
        col = tk.Frame(cuerpo.interior, bg=C["fondo"])
        col.pack(pady=px(26), padx=px(20))
        p = app.perfil

        if d.get("desafio"):
            if not d["primera"]:
                titulo = "¡Desafío resuelto otra vez!"
                sub = "Práctica: sin XP extra."
            elif d["vio_solucion"]:
                titulo = "¡Desafío terminado!"
                sub = "Con solución: +5 XP."
            else:
                titulo = "¡Desafío del día superado!"
                sub = "Sin ayuda: +10 XP extra." if d["sin_ayuda"] else ""
        elif d.get("salto"):
            ultima = d["etapas"][-1]["numero"]
            if d["aprobado"]:
                titulo = "¡Secciones superadas!" if len(d["etapas"]) > 1 else "¡Sección superada!"
                siguiente = f" Sigues en la Sección {ultima + 1}." if ultima < len(SECCIONES) else ""
                sub = f"{d['puntos']} de {d['total']} correctas.{siguiente}"
            else:
                titulo = "Examen no aprobado"
                sub = f"{d['puntos']} de {d['total']} correctas. Aprobado: {round(NOTA_SALTAR_ETAPA * 100)} %."
        elif d.get("relampago"):
            titulo = "¡Reto relámpago terminado!"
            sub = (f"{d['aciertos']} de {d['total']} aciertos. "
                   + ("¡Nuevo récord!" if d["record"] else f"Récord: {d['mejor']} puntos."))
        elif d["proyecto"]:
            titulo = "¡Proyecto completado!" if d["aprobado"] else "¡Proyecto terminado!"
            detalle = " · ".join(f"Parte {i + 1}: {pts}" for i, pts in enumerate(d["partes"]))
            sub = (f"{d['etapa']['proyecto']['titulo']} — {detalle}\n"
                   + ("Siguiente sección desbloqueada." if d["aprobado"]
                      else f"Aprobado: {round(NOTA_APROBAR_PROYECTO * 100)} %."))
        else:
            titulo = "¡Lección completada!"
            sub = "Sin errores." if d["errores"] == 0 else ""
        etiqueta(col, titulo, "enorme", fg=C["exito"] if d.get("aprobado", True) else C["naranja"]).pack()
        etiqueta(col, sub, "normal", fg=C["suave"], wraplength=600, justify="center").pack(pady=(px(4), px(16)))

        stats = tk.Frame(col, bg=C["fondo"])
        stats.pack()
        cajas = [("XP ganada", f"+{d['xp']}", C["amarillo"]), ("Tiempo", _formato_tiempo(d["tiempo"]), C["primario"])]
        if d.get("desafio"):
            cajas.append(("Desafíos", str(d["total_desafios"]), C["naranja"]))
        elif d.get("salto"):
            cajas.append(("Nota", f"{round(d['nota'] * 100)} %", C["exito"] if d["aprobado"] else C["error"]))
        elif d.get("relampago"):
            cajas = [("Puntos", str(d["puntos"]), C["naranja"]),
                     ("Estrellas", "★" * d["estrellas"] + "☆" * (3 - d["estrellas"]), C["amarillo"]),
                     ("XP ganada", f"+{d['xp']}", C["exito"])]
        elif d["proyecto"]:
            cajas.append(("Nota", f"{round(d['nota'] * 100)} %", C["exito"] if d["aprobado"] else C["error"]))
        else:
            cajas.append(("Precisión", f"{round(d['precision'] * 100)} %", C["exito"]))
        # Gemas ganadas: 1 por cada 10 XP (cuenta los cruces de decena).
        ganadas = p["xp"] // 10 - (p["xp"] - d["xp"]) // 10
        if ganadas > 0:
            cajas.append(("Gemas", f" +{ganadas}", "#1E95D2"))
        from .iconos import gema
        for nombre, valor, color in cajas:
            t = tk.Frame(stats, bg=color, padx=px(2), pady=px(2))
            t.pack(side="left", padx=px(8))
            etiqueta(t, nombre, "peque_negrita", fg="#FFFFFF", bg=color).pack(fill="x")
            extra = {"image": gema(px(24)), "compound": "left"} if nombre == "Gemas" else {}
            etiqueta(t, valor, "titulo", fg=color, bg=C["tarjeta"], padx=px(22), pady=px(8), **extra).pack(fill="x")

        estado, dias = progreso.estado_racha(p)
        racha = Tarjeta(col, padding=14)
        racha.pack(pady=(px(20), px(6)), fill="x")
        SpriteRacha(racha, "activa", 2, ligero=app.ligero, bg=C["tarjeta"]).pack(side="left")
        txt = tk.Frame(racha, bg=C["tarjeta"])
        txt.pack(side="left", padx=px(12))
        if d["racha_subio"]:
            etiqueta(txt, f"¡Tu racha subió a {dias} día{'s' if dias != 1 else ''}!", "subtitulo",
                     fg=C["naranja"]).pack(anchor="w")
            etiqueta(txt, "Vuelve mañana para mantenerla encendida.", "peque", fg=C["suave"]).pack(anchor="w")
        else:
            etiqueta(txt, f"Racha: {dias} día{'s' if dias != 1 else ''}", "subtitulo",
                     fg=C["naranja"]).pack(anchor="w")

        if d["nivel_nuevo"]:
            etiqueta(col, f"★  ¡Subiste al nivel {d['nivel_nuevo']}!  ★", "subtitulo",
                     fg=C["primario"]).pack(pady=px(8))

        if d["nuevos_logros"]:
            etiqueta(col, "¡Nuevos logros!", "subtitulo").pack(pady=(px(12), px(4)))
            caja = tk.Frame(col, bg=C["fondo"])
            caja.pack()
            mayor = {}  # si un logro subió varios niveles, mostrar solo el más alto
            for logro, nivel in d["nuevos_logros"]:
                mayor[logro["id"]] = (logro, max(nivel, mayor.get(logro["id"], (None, 0))[1]))
            for k, (logro, nivel) in enumerate(list(mayor.values())[:6]):
                info = logros.NIVELES[nivel - 1]
                t = Tarjeta(caja, padding=8)
                t.grid(row=k // 3, column=k % 3, padx=px(5), pady=px(5), sticky="nsew")
                cv = tk.Canvas(t, width=px(48), height=px(60), bg=C["tarjeta"], highlightthickness=0)
                cv.pack(side="left")
                dibujar_medalla(cv, 24, 24, 20, info["color"], logro["simbolo"])
                tx = tk.Frame(t, bg=C["tarjeta"])
                tx.pack(side="left", padx=px(6))
                etiqueta(tx, logro["nombre"], "peque_negrita").pack(anchor="w")
                etiqueta(tx, f"Nivel {info['nombre']} ({nivel}/5)", "peque", fg=info["color"]).pack(anchor="w")
            pendiente = logros.total_por_reclamar(p)
            if pendiente:
                from .iconos import gema
                tk.Label(col, text=f"  Reclama +{pendiente} gemas en Logros", image=gema(px(18)), compound="left",
                         font=F["negrita"], fg=C["exito_texto"], bg=C["fondo"]).pack(pady=(px(6), px(0)))

        if d.get("relampago") and d["fallos"]:
            t = Tarjeta(col, padding=16)
            t.pack(pady=px(14), fill="x")
            etiqueta(t, "Repasa las que fallaste", "subtitulo").pack(anchor="w", pady=(px(0), px(6)))
            for it in d["fallos"]:
                fila = tk.Frame(t, bg=C["tarjeta"])
                fila.pack(fill="x", pady=px(4))
                if it.get("codigo"):
                    bloque_codigo(fila, it["codigo"], F["mono_peque"]).pack(side="left", anchor="n")
                else:
                    etiqueta(fila, it["pregunta"], "normal", bg=C["tarjeta"]).pack(side="left", anchor="n")
                etiqueta(fila, f"→  {it['respuestas'][0]}", "subtitulo", fg=C["exito"],
                         bg=C["tarjeta"]).pack(side="left", anchor="n", padx=px(14))

        if d.get("diploma"):
            dip, gran = d["diploma"], d["gran_etapa"]
            t = Tarjeta(col, padding=16, borde=C["amarillo"])
            t.pack(pady=px(14), fill="x")
            etiqueta(t, f"¡Completaste la Etapa {gran['numero']} y ganaste tu DIPLOMA!", "subtitulo",
                     fg=gran["color"]).pack(anchor="w")
            etiqueta(t, f"{gran['titulo']} · Nivel: {dip['nivel']}", "negrita").pack(anchor="w")
            etiqueta(t, gran["nivel"]["referencia"], "peque", fg=C["suave"]).pack(anchor="w")
            from .app import abrir_archivo, guardar_copia
            botones = tk.Frame(t, bg=C["tarjeta"])
            botones.pack(anchor="w", pady=(px(10), px(0)))
            Boton(botones, "Abrir diploma (PDF)", lambda: abrir_archivo(dip["archivo"]),
                  color=gran["color"]).pack(side="left")
            ruta = etiqueta(t, "", "peque", fg=C["exito_texto"], wraplength=560, justify="left")
            ruta.pack(anchor="w", pady=(px(6), px(0)))

            def guardar():
                destino = guardar_copia(self, dip["archivo"])
                if destino and ruta.winfo_exists():
                    ruta.configure(text=f"✓ Guardado en: {destino}")

            boton_suave(botones, "Guardar una copia…", guardar, fuente=F["peque_negrita"]).pack(
                side="left", padx=px(8))
            self.after(700, guardar)   # al ganarlo, se pregunta enseguida dónde guardarlo
        elif d.get("proyecto") and d.get("aprobado"):
            gran = d["gran_etapa"]
            t = Tarjeta(col, padding=14)
            t.pack(pady=px(14), fill="x")
            etiqueta(t, f"Diploma de la Etapa {gran['numero']}: {d['hechas']} de {d['total_secciones']} "
                        "secciones completadas", "negrita", fg=gran["color"]).pack(anchor="w")
            barra = BarraProgreso(t, alto=12, color=gran["color"], ancho=400)
            barra.pack(anchor="w", fill="x", pady=(px(6), px(0)))
            barra.poner(d["hechas"] / d["total_secciones"])

        botones = tk.Frame(col, bg=C["fondo"])
        botones.pack(pady=px(18))
        if d.get("salto") and not d["aprobado"]:
            destino = SECCIONES.index(d["etapas"][-1])
            boton_suave(botones, "Intentar de nuevo", lambda: app.ir_salto(destino)).pack(side="left", padx=px(6))
        if d.get("relampago"):
            boton_suave(botones, "Jugar otra vez", lambda: app.ir_relampago(d["etapa"])).pack(side="left", padx=px(6))
            Boton(botones, "Reto legendario  →", lambda: app.ir_relampago(d["etapa"], legendario=True),
                  color="#7C3AED").pack(side="left", padx=px(6))
        if d["proyecto"] and not d["aprobado"]:
            boton_suave(botones, "Repetir proyecto", lambda: app.ir_proyecto(d["etapa"])).pack(side="left", padx=px(6))
        Boton(botones, "Continuar  →", app.ir_inicio, color=C["exito"], padx=px(30)).pack(side="left", padx=px(6))
        self.after(150, lambda: self._sonidos(d))

    def al_enter(self):
        self.app.ir_inicio()

    def _sonidos(self, d):
        """Celebración al terminar con éxito (como en Duolingo) y un brillo si
        además hay logros nuevos o se sube de nivel."""
        if d.get("aprobado", True):
            sonido.reproducir("celebracion")
            if d.get("nuevos_logros") or d.get("nivel_nuevo"):
                self.after(1500, lambda: sonido.reproducir("logro"))
        elif d.get("nuevos_logros") or d.get("nivel_nuevo"):
            sonido.reproducir("logro")
