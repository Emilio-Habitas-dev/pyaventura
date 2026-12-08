"""Estudio de dibujo: programas con la tortuga (turtle) dibujados en un Canvas."""
import tkinter as tk

from .. import logros, progreso, sonido
from ..config import C
from ..ejecutor import en_segundo_plano
from ..config import SINTAXIS
from ..retos_dibujo import EJEMPLO_GUIA, INICIAL, ORDENES, RETOS, TODAS_LAS_ORDENES
from ..tortuga import PARECIDO_MINIMO, dibujar, similitud
from .extras import _Base
from .widgets import (F, BarraProgreso, Boton, Consola, EditorCodigo, Tarjeta, atajos_editor, ayuda, boton_borrar,
                      boton_suave, etiqueta, mezclar, px)

XP_RETO = 15
LIBRE = {"id": "libre", "titulo": "Lienzo libre", "enunciado": "Dibuja lo que quieras.", "solucion": "",
         "entradas": [""], "pista": "", "inicial": INICIAL, "ordenes": TODAS_LAS_ORDENES}
GUIA = {"id": "guia", "titulo": "📘 Guía"}


class LienzoTortuga(tk.Canvas):
    def __init__(self, parent, lado=440, ligero=False):
        self.lado = px(lado)
        super().__init__(parent, width=self.lado, height=self.lado, bg="#FFFFFF", highlightthickness=2,
                         highlightbackground=C["borde"])
        self.ligero = ligero
        self._tarea = None

    def _transformar(self, dibujos):
        xs, ys = [0.0], [0.0]
        for d in dibujos:
            for op in d["ops"]:
                if op[0] == "s":
                    xs += [op[1], op[3]]
                    ys += [op[2], op[4]]
                elif op[0] == "p":
                    xs += [p[0] for p in op[1]]
                    ys += [p[1] for p in op[1]]
                elif op[0] == "d":       # un punto ocupa su diámetro completo
                    r = op[3] / 2
                    xs += [op[1] - r, op[1] + r]
                    ys += [op[2] - r, op[2] + r]
                else:
                    xs.append(op[1])
                    ys.append(op[2])
        ancho, alto = max(xs) - min(xs), max(ys) - min(ys)
        margen = px(30)
        escala = min(2.0, (self.lado - 2 * margen) / max(ancho, alto, 1))
        cx, cy = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
        self.a_lienzo = lambda x, y: (self.lado / 2 + (x - cx) * escala, self.lado / 2 - (y - cy) * escala)
        self.escala = escala

    def mostrar(self, dibujo=None, objetivo=None, animar=True):
        if self._tarea:
            self.after_cancel(self._tarea)
            self._tarea = None
        self.delete("all")
        dibujos = [d for d in (dibujo, objetivo) if d]
        self._transformar(dibujos)
        self.configure(bg=self._color_valido(dibujo["bg"] if dibujo else "white", "#FFFFFF"))
        if objetivo:
            for op in objetivo["ops"]:
                if op[0] == "s":
                    self.create_line(*self.a_lienzo(op[1], op[2]), *self.a_lienzo(op[3], op[4]),
                                     fill="#D9DCF0", width=max(4, px(5)), capstyle="round")
        if not dibujo:
            return
        ops = dibujo["ops"]
        if self.ligero or not animar or len(ops) < 2:
            self._pintar(ops, 0, len(ops))
            self._tortugas(dibujo)
            return
        por_tic = max(1, len(ops) // 90)

        def tic(i=0):
            fin = min(len(ops), i + por_tic)
            self._pintar(ops, i, fin)
            if fin < len(ops):
                self._tarea = self.after(16, lambda: tic(fin))
            else:
                self._tarea = None
                self._tortugas(dibujo)

        tic()

    def _color_valido(self, color, defecto):
        try:
            self.winfo_rgb(color)
            return color
        except tk.TclError:
            return defecto

    def _pintar(self, ops, inicio, fin):
        for op in ops[inicio:fin]:
            if op[0] == "s":
                self.create_line(*self.a_lienzo(op[1], op[2]), *self.a_lienzo(op[3], op[4]),
                                 fill=self._color_valido(op[5], "#000000"),
                                 width=max(1, op[6] * self.escala ** 0.5), capstyle="round")
            elif op[0] == "p":
                puntos = [v for p in op[1] for v in self.a_lienzo(*p)]
                self.create_polygon(*puntos, fill=self._color_valido(op[2], "#000000"), outline="", tags="relleno")
                self.tag_lower("relleno")
            elif op[0] == "d":
                x, y = self.a_lienzo(op[1], op[2])
                r = op[3] * self.escala / 2
                self.create_oval(x - r, y - r, x + r, y + r, fill=self._color_valido(op[4], "#000000"), outline="")
            elif op[0] == "t":
                x, y = self.a_lienzo(op[1], op[2])
                self.create_text(x, y, text=op[3], anchor="sw", fill=self._color_valido(op[4], "#000000"),
                                 font=F["normal"])

    def _tortugas(self, dibujo):
        import math
        for x, y, h in dibujo.get("tortugas", []):
            cx, cy = self.a_lienzo(x, y)
            r = px(9)
            puntos = []
            for ang, d in ((0, r), (140, r * 0.8), (220, r * 0.8)):
                a = math.radians(h + ang)
                puntos += [cx + d * math.cos(a), cy - d * math.sin(a)]
            self.create_polygon(*puntos, fill=C["exito"], outline="#11683A")


class PantallaDibujo(_Base):
    titulo = "Estudio de dibujo"
    subtitulo = "Programa con la tortuga"

    def __init__(self, app):
        super().__init__(app)
        self.datos = app.perfil.setdefault("dibujo", {"hechos": [], "codigo": {}})
        self.reto = None
        self.objetivo = None
        avance = tk.Frame(self.cab, bg=C["tarjeta"])
        avance.pack(side="left", padx=px(18))
        self.lbl_avance = etiqueta(avance, "", "peque_negrita", fg=C["primario"])
        self.lbl_avance.pack(anchor="w")
        self.barra_avance = BarraProgreso(avance, alto=8, color=C["exito"], ancho=160)
        self.barra_avance.pack(anchor="w", pady=(px(2), px(0)))
        self._actualizar_avance()

        chips = tk.Frame(self.cont, bg=C["fondo"])
        chips.pack(fill="x", pady=(px(0), px(10)))
        self.botones_retos = {}
        for k, r in enumerate([GUIA] + RETOS + [LIBRE]):
            hecho = r["id"] in self.datos["hechos"]
            b = boton_suave(chips, ("✓ " if hecho else "") + r["titulo"], lambda r=r: self.elegir(r),
                            fuente=F["peque_negrita"], padx=px(10), pady=px(5))
            b.grid(row=k // 6, column=k % 6, sticky="ew", padx=px(3), pady=px(3))
            self.botones_retos[r["id"]] = b
        for col in range(6):
            chips.columnconfigure(col, weight=1)

        cuerpo = tk.Frame(self.cont, bg=C["fondo"])
        cuerpo.pack(fill="both", expand=True)
        izq = tk.Frame(cuerpo, bg=C["fondo"])
        izq.pack(side="left", fill="both", expand=True, anchor="n")
        der = tk.Frame(cuerpo, bg=C["fondo"])
        der.pack(side="left", anchor="n", padx=(px(16), px(0)))

        self.lbl_titulo = etiqueta(izq, "", "titulo")
        self.lbl_titulo.pack(anchor="w")
        self.lbl_enunciado = etiqueta(izq, "", "normal", wraplength=px(560), justify="left")
        self.lbl_enunciado.pack(anchor="w", pady=(px(2), px(6)))
        self.marco_ordenes = tk.Frame(izq, bg=C["fondo"])     # las órdenes que necesita este reto
        self.marco_ordenes.pack(anchor="w", fill="x")
        self.guia = tk.Frame(izq, bg=C["fondo"])              # guía interactiva (se muestra en «Guía»)
        self._armar_guia()
        self.editor = EditorCodigo(izq, "", alto=14)
        self.editor.texto.configure(width=58)
        self.editor.pack(fill="x", pady=(px(8), px(6)))
        fila = tk.Frame(izq, bg=C["fondo"])
        fila.pack(fill="x")
        self.btn_ejecutar = Boton(fila, "▶  Dibujar", self._dibujar, color=C["primario"], padx=px(18))
        self.btn_ejecutar.pack(side="left")
        self.btn_comprobar = Boton(fila, "Comprobar", self._comprobar, color=C["exito"], padx=px(18))
        self.btn_comprobar.pack(side="left", padx=px(8))
        self.btn_pista = boton_suave(fila, "Pista", self._pista, fuente=F["peque_negrita"])
        self.btn_pista.pack(side="left")
        self.btn_solucion = boton_suave(fila, "Ver solución", self._solucion, fuente=F["peque_negrita"])
        btn_borrar = boton_borrar(fila, self.editor, lambda: (self.reto or {}).get("inicial", ""))
        btn_borrar.pack(side="right")
        ayuda(self.btn_ejecutar, ("Dibuja con tu código", "Ctrl+E"))
        atajos_editor(self.editor, self.btn_ejecutar, None, btn_borrar)
        self.caja_entrada_marco = tk.Frame(izq, bg=C["fondo"])
        etiqueta(self.caja_entrada_marco, "Entrada para input() (una por línea):", "peque", fg=C["suave"]).pack(anchor="w")
        self.caja_entrada = tk.Text(self.caja_entrada_marco, height=2, width=30, font=F["mono_peque"], bd=0,
                                    highlightthickness=1, highlightbackground=C["borde"], bg=C["tarjeta"],
                                    padx=px(8), pady=px(4))
        self.caja_entrada.pack(anchor="w")
        self.lbl_estado = etiqueta(izq, "", "negrita", wraplength=px(560), justify="left")
        self.lbl_estado.pack(anchor="w", pady=(px(8), px(0)))
        self.consola = Consola(izq, alto=3)

        self.lienzo = LienzoTortuga(der, ligero=app.ligero)
        self.lienzo.pack()
        self.lbl_leyenda = etiqueta(der, "", "peque", fg=C["suave"])
        self.lbl_leyenda.pack(anchor="w", pady=(px(4), px(0)))

        self.izq, self.der = izq, der
        self._piezas_reto = [self.lbl_enunciado, self.marco_ordenes, self.editor, fila]
        primero = next((r for r in RETOS if r["id"] not in self.datos["hechos"]), None)
        # La primera vez se abre la guía; después, el primer reto sin hacer.
        self.elegir(GUIA if not self.datos["hechos"] else primero or RETOS[0])

    # ── avance, órdenes y guía ───────────────────────────────────────────
    def _actualizar_avance(self):
        hechos = sum(1 for r in RETOS if r["id"] in self.datos["hechos"])
        self.lbl_avance.configure(text=f"Vas por: {hechos} de {len(RETOS)} retos")
        self.barra_avance.poner(hechos / len(RETOS))

    def _chip(self, parent, texto, bg):
        return tk.Label(parent, text=" " + texto + " ", font=F["mono_peque"], bg=C["codigo_fondo"],
                        fg=SINTAXIS["funcion"], padx=px(4), pady=px(1))

    def _mostrar_ordenes(self, claves):
        for w in self.marco_ordenes.winfo_children():
            w.destroy()
        titulo = "Todas las órdenes:" if len(claves) > 8 else "Órdenes que vas a necesitar:"
        etiqueta(self.marco_ordenes, titulo, "peque_negrita", fg=C["suave"]).grid(
            row=0, column=0, columnspan=4, sticky="w", pady=(px(0), px(4)))
        columnas = 1   # una orden por renglón: no empuja el lienzo fuera de la pantalla
        for k, clave in enumerate(claves):
            firma, desc, _ = ORDENES[clave]
            fila, col = 1 + k // columnas, (k % columnas) * 2
            self._chip(self.marco_ordenes, firma, C["fondo"]).grid(row=fila, column=col, sticky="w",
                                                                   pady=px(2), padx=(px(0), px(8)))
            etiqueta(self.marco_ordenes, desc, "peque", fg=C["texto"]).grid(row=fila, column=col + 1, sticky="w",
                                                                           padx=(px(0), px(18)))

    def _armar_guia(self):
        g = self.guia
        etiqueta(g, "La tortuga empieza en el centro, mirando a la derecha y con el lápiz abajo. "
                 "Pulsa ▶ en cada orden para verla dibujar.", "normal", wraplength=px(560),
                 justify="left").pack(anchor="w", pady=(px(0), px(10)))
        for clave in TODAS_LAS_ORDENES:
            firma, desc, ejemplo = ORDENES[clave]
            t = Tarjeta(g, padding=10)
            t.pack(fill="x", pady=px(3))
            arriba = tk.Frame(t, bg=C["tarjeta"])
            arriba.pack(fill="x")
            self._chip(arriba, firma, C["tarjeta"]).pack(side="left")
            etiqueta(arriba, desc, "normal").pack(side="left", padx=px(10))
            boton_suave(arriba, "▶ Ver", lambda e=ejemplo, t=t: self._ver_ejemplo(e, t),
                        fuente=F["peque_negrita"], padx=px(10), pady=px(3)).pack(side="right")
            tk.Label(t, text=ejemplo, font=F["mono_peque"], bg=C["tarjeta"], fg=C["suave"], justify="left",
                     anchor="w").pack(anchor="w", pady=(px(4), px(0)))
        ej = Tarjeta(g, padding=14, borde=C["primario"])
        ej.pack(fill="x", pady=(px(12), px(4)))
        etiqueta(ej, f"Ejemplo completo: {EJEMPLO_GUIA['titulo']}", "subtitulo").pack(anchor="w")
        etiqueta(ej, "Combina rellenos, goto, penup, setheading y dot.", "peque", fg=C["suave"]).pack(anchor="w")
        from .widgets import bloque_codigo
        bloque_codigo(ej, EJEMPLO_GUIA["codigo"], F["mono_peque"]).pack(anchor="w", pady=px(8))
        botones = tk.Frame(ej, bg=C["tarjeta"])
        botones.pack(anchor="w")
        Boton(botones, "▶  Ver dibujo", lambda: self._ver_ejemplo(EJEMPLO_GUIA["codigo"], ej, 300),
              color=C["primario"], padx=px(16)).pack(side="left")
        boton_suave(botones, "Abrirlo en el Lienzo libre", self._ejemplo_al_lienzo,
                    fuente=F["peque_negrita"]).pack(side="left", padx=px(8))

    def _ver_ejemplo(self, codigo, tarjeta, lado=190):
        """Dibuja el ejemplo dentro de su propia tarjeta (siempre a la vista)."""
        lienzo = getattr(tarjeta, "_lienzo", None)
        if lienzo is None:
            lienzo = tarjeta._lienzo = LienzoTortuga(tarjeta, lado=lado, ligero=self.app.ligero)
            lienzo.pack(anchor="w", pady=(px(8), px(0)))

        def listo(r):
            if lienzo.winfo_exists() and isinstance(r, tuple):
                lienzo.mostrar(r[1])
        en_segundo_plano(self, dibujar, listo, INICIAL + codigo)

    def _ejemplo_al_lienzo(self):
        self.datos["codigo"]["libre"] = INICIAL + EJEMPLO_GUIA["codigo"]
        self.elegir(LIBRE)

    # ── retos ────────────────────────────────────────────────────────────
    def elegir(self, reto):
        if self.reto:
            self._guardar_codigo()
        self.reto = reto
        es_guia = reto["id"] == "guia"
        if es_guia:
            for w in self._piezas_reto + [self.caja_entrada_marco, self.lbl_estado, self.consola]:
                w.pack_forget()
            self.guia.pack(anchor="w", fill="x", after=self.lbl_titulo)
            self.der.pack_forget()      # en la guía cada orden tiene su propio dibujo
        else:
            self.guia.pack_forget()
            self.der.pack(side="left", anchor="n", padx=(px(16), px(0)))
            self.lbl_enunciado.pack(anchor="w", pady=(px(2), px(6)), after=self.lbl_titulo)
            self.marco_ordenes.pack(anchor="w", fill="x", after=self.lbl_enunciado)
            self.editor.pack(fill="x", pady=(px(8), px(6)), after=self.marco_ordenes)
            self._piezas_reto[3].pack(fill="x", after=self.editor)
            self.lbl_estado.pack(anchor="w", pady=(px(8), px(0)), after=self._piezas_reto[3])
            self._mostrar_ordenes(reto["ordenes"])
        self.vio_solucion = False
        for rid, b in self.botones_retos.items():
            activo = rid == reto["id"]
            b.configure(bg=C["primario"] if activo else C["primario_claro"],
                        fg="#FFFFFF" if activo else C["primario"])
            b.color = C["primario"] if activo else C["primario_claro"]
            b.fg = "#FFFFFF" if activo else C["primario"]
        self.lbl_titulo.configure(text=reto["titulo"])
        if es_guia:
            self.objetivo = None
            self.lienzo.mostrar()
            self.lbl_leyenda.configure(text="")
            return
        self.lbl_enunciado.configure(text=reto["enunciado"])
        self.editor.poner(self.datos["codigo"].get(reto["id"], reto["inicial"]))
        libre = reto["id"] == "libre"
        for b in (self.btn_comprobar, self.btn_pista):
            b.pack_forget()
        self.btn_solucion.pack_forget()
        if not libre:
            self.btn_comprobar.pack(side="left", padx=px(8))
            self.btn_pista.pack(side="left")
        self.caja_entrada.delete("1.0", "end")
        self.caja_entrada_marco.pack_forget()
        if reto["entradas"][0] or libre:
            self.caja_entrada.insert("1.0", reto["entradas"][0])
            self.caja_entrada_marco.pack(anchor="w", pady=(px(8), px(0)), before=self.lbl_estado)
        self.lbl_estado.configure(text="")
        self.consola.pack_forget()
        self.objetivo = None
        self.lienzo.mostrar()
        self.lbl_leyenda.configure(text="")
        if not libre:
            self.lbl_leyenda.configure(text="En gris: la figura que hay que dibujar.")
            en_segundo_plano(self, dibujar, self._objetivo_listo, reto["solucion"], reto["entradas"][0])

    def _objetivo_listo(self, r):
        if not self.winfo_exists() or not isinstance(r, tuple):
            return
        self.objetivo = r[1]
        self.lienzo.mostrar(None, self.objetivo)

    def _guardar_codigo(self):
        if self.reto["id"] != "guia":
            self.datos["codigo"][self.reto["id"]] = self.editor.obtener()

    def al_salir(self):
        self._guardar_codigo()

    def _volver(self):
        self.al_salir()
        self.app.guardar()
        super()._volver()

    # ── acciones ─────────────────────────────────────────────────────────
    def _entrada(self):
        return self.caja_entrada.get("1.0", "end-1c")

    def _mostrar_error(self, res):
        if res.ok:
            self.consola.pack_forget()
            return
        self.consola.pack(fill="x", pady=(px(8), px(0)))
        self.consola.mostrar([(res.salida, None), ("\n" + res.mensaje_error() if res.salida else res.mensaje_error(), "error")])

    def _dibujar(self):
        self._guardar_codigo()
        self.btn_ejecutar.activar(False)
        self.lbl_estado.configure(text="")

        def listo(r):
            if not self.winfo_exists():
                return
            self.btn_ejecutar.activar(True)
            if not isinstance(r, tuple):
                return
            res, dib = r
            self._mostrar_error(res)
            if res.ok and res.salida:
                self.consola.pack(fill="x", pady=(px(8), px(0)))
                self.consola.mostrar([(res.salida, None)])
            self.lienzo.mostrar(dib, self.objetivo)

        en_segundo_plano(self, dibujar, listo, self.editor.obtener(), self._entrada())

    def _comprobar(self):
        self._guardar_codigo()
        self.btn_comprobar.activar(False)
        self.btn_comprobar.cambiar("Comprobando...")
        reto, codigo = self.reto, self.editor.obtener()

        def trabajo():
            for entrada in reto["entradas"]:
                res, dib = dibujar(codigo, entrada)
                if not res.ok:
                    return False, entrada, res, dib, None, 0
                _, obj = dibujar(reto["solucion"], entrada)
                parecido = similitud(dib, obj)
                if parecido < PARECIDO_MINIMO:
                    return False, entrada, res, dib, obj, parecido
            return True, entrada, res, dib, obj, parecido

        def listo(r):
            if not self.winfo_exists() or self.reto is not reto:
                return
            self.btn_comprobar.activar(True)
            self.btn_comprobar.cambiar("Comprobar")
            if not isinstance(r, tuple):
                return
            ok, entrada, res, dib, obj, parecido = r
            self._mostrar_error(res)
            if entrada != self._entrada() and obj:
                self.caja_entrada.delete("1.0", "end")
                self.caja_entrada.insert("1.0", entrada)
            self.lienzo.mostrar(dib, obj or self.objetivo)
            if ok:
                sonido.reproducir("correcto")
                nuevo = reto["id"] not in self.datos["hechos"]
                texto = "¡Figura correcta!"
                if nuevo:
                    self.datos["hechos"].append(reto["id"])
                    self.botones_retos[reto["id"]].configure(text="✓ " + reto["titulo"])
                    self._actualizar_avance()
                    if not self.vio_solucion:
                        progreso.sumar_xp(self.app.perfil, XP_RETO)
                        self.app.perfil["stats"]["codigo"] += 1
                        texto += f"  +{XP_RETO} XP"
                    progreso.registrar_dia(self.app.perfil)
                    logros.evaluar(self.app.perfil)
                    self.app.guardar()
                self.lbl_estado.configure(text=texto, fg=C["exito"])
            else:
                sonido.reproducir("incorrecto")
                if not res.ok:
                    self.lbl_estado.configure(text="El programa tiene un error.", fg=C["naranja"])
                else:
                    con = f" (con la entrada {entrada.replace(chr(10), ', ')})" if entrada else ""
                    self.lbl_estado.configure(
                        text=f"La figura se parece en un {round(parecido * 100)} %{con}. En gris está la que "
                             "hay que dibujar.", fg=C["naranja"])

        en_segundo_plano(self, trabajo, listo)

    def _pista(self):
        self.lbl_estado.configure(text="Pista: " + self.reto["pista"], fg=C["primario"])
        self.btn_solucion.pack(side="left", padx=px(6))

    def _solucion(self):
        self.vio_solucion = True
        self.editor.poner(self.reto["solucion"])
        self.lbl_estado.configure(text="Solución cargada. Pulsa Dibujar para verla.", fg=C["suave"])
