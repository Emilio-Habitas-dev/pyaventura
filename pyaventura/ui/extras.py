"""Logros, certificados, zona libre y ajustes."""
import tkinter as tk
from pathlib import Path

import threading

from .. import certificado, librerias, logros, progreso, sonido
from ..config import APP_NOMBRE, C, CERTIFICADOS, DATOS, VERSION
from ..contenido import ETAPAS, secciones_de
from ..ejecutor import ejecutar, en_segundo_plano
from .app import abrir_archivo, carpeta_inicio, exportar_perfil, importar_perfil
from .widgets import (F, BarraProgreso, Boton, Consola, Desplazable, EditorCodigo, Tarjeta,
                      atajos_editor, ayuda, boton_borrar, boton_suave, dibujar_medalla, escalar_canvas, etiqueta,
                      fpt, mezclar, px)


class _Base(tk.Frame):
    titulo = ""
    subtitulo = ""

    def __init__(self, app):
        super().__init__(app, bg=C["fondo"])
        self.app = app
        cab = tk.Frame(self, bg=C["tarjeta"], highlightbackground=C["borde"], highlightthickness=1,
                       padx=px(14), pady=px(10))
        cab.pack(fill="x")
        self.cab = cab
        boton_suave(cab, "←  Volver", self._volver, fuente=F["peque_negrita"], padx=px(12), pady=px(6)).pack(side="left")
        etiqueta(cab, self.titulo, "subtitulo").pack(side="left", padx=px(14))
        etiqueta(cab, self.subtitulo, "peque", fg=C["suave"]).pack(side="left")
        self.cuerpo = Desplazable(self)
        self.cuerpo.pack(fill="both", expand=True)
        self.cont = tk.Frame(self.cuerpo.interior, bg=C["fondo"])
        self.cont.pack(fill="both", expand=True, padx=px(24), pady=px(16))

    def _volver(self):
        self.app.ir_inicio()


class PantallaLogros(_Base):
    titulo = "Logros"

    def __init__(self, app):
        super().__init__(app)
        self._dibujar()

    def _dibujar(self, aviso=""):
        from .iconos import gema
        for w in self.cont.winfo_children():
            w.destroy()
        p = self.app.perfil
        total = sum(logros.nivel_actual(p, l)[0] for l in logros.LOGROS)
        fila = tk.Frame(self.cont, bg=C["fondo"])
        fila.pack(fill="x", pady=(px(0), px(8)))
        etiqueta(fila, f"{total} de {len(logros.LOGROS) * 5} niveles", "negrita", fg=C["suave"]).pack(side="left")
        pendiente = logros.total_por_reclamar(p)
        if pendiente:
            Boton(fila, f" Reclamar todo (+{pendiente})", self._reclamar_todo, color=C["exito"],
                  fuente=F["peque_negrita"], padx=px(14), pady=px(6), image=gema(px(18)), compound="left").pack(side="right")
        if aviso:
            tk.Label(self.cont, text=f"  {aviso}", image=gema(px(22)), compound="left", font=F["subtitulo"],
                     fg=C["exito_texto"], bg=C["exito_claro"], padx=px(14), pady=px(8)).pack(fill="x", pady=(px(0), px(8)))
        rejilla = tk.Frame(self.cont, bg=C["fondo"])
        rejilla.pack(fill="x")
        rejilla.columnconfigure(0, weight=1, uniform="l")
        rejilla.columnconfigure(1, weight=1, uniform="l")
        for k, logro in enumerate(logros.LOGROS):
            self._tarjeta(rejilla, logro).grid(row=k // 2, column=k % 2, sticky="nsew", padx=px(6), pady=px(6))

    def _tarjeta(self, parent, logro):
        p = self.app.perfil
        nivel, valor = logros.nivel_actual(p, logro)
        t = Tarjeta(parent, padding=14)
        color = logros.NIVELES[nivel - 1]["color"] if nivel else C["bloqueado"]
        cv = tk.Canvas(t, width=px(74), height=px(92), bg=C["tarjeta"], highlightthickness=0)
        cv.pack(side="left", anchor="n")
        dibujar_medalla(cv, 37, 36, 30, color, logro["simbolo"], apagada=nivel == 0)
        info = tk.Frame(t, bg=C["tarjeta"])
        info.pack(side="left", fill="both", expand=True, padx=(px(10), px(0)))
        etiqueta(info, logro["nombre"], "subtitulo").pack(anchor="w")
        nombre_nivel = logros.NIVELES[nivel - 1]["nombre"] if nivel else "Sin desbloquear"
        etiqueta(info, f"{nombre_nivel} · {nivel}/5", "peque_negrita",
                 fg=mezclar(color, "#000000", .2)).pack(anchor="w")
        pips = tk.Canvas(info, width=px(5 * 24), height=px(20), bg=C["tarjeta"], highlightthickness=0)
        pips.pack(anchor="w", pady=px(4))
        for i, nv in enumerate(logros.NIVELES):
            relleno = nv["color"] if i < nivel else C["borde"]
            pips.create_oval(i * 24 + 2, 2, i * 24 + 18, 18, fill=relleno, outline="")
        escalar_canvas(pips)
        if nivel < 5:
            meta = logro["umbrales"][nivel]
            previo = logro["umbrales"][nivel - 1] if nivel else 0
            sig = logros.NIVELES[nivel]["nombre"]
            etiqueta(info, f"Para {sig}: " + logros.texto_meta(logro, meta), "peque",
                     wraplength=330, justify="left").pack(anchor="w")
            barra = BarraProgreso(info, alto=10, color=logros.NIVELES[nivel]["color"], ancho=200)
            barra.pack(anchor="w", fill="x", pady=(px(4), px(0)))
            barra.poner((valor - previo) / max(1, meta - previo))
            etiqueta(info, f"{valor} / {meta}", "peque", fg=C["suave"]).pack(anchor="w")
        else:
            etiqueta(info, "Nivel máximo", "peque_negrita", fg=C["exito"]).pack(anchor="w")
        gemas, niveles = logros.por_reclamar(p, logro)
        if gemas:
            from .iconos import gema
            texto = f" Reclamar +{gemas}" + (f"  ({niveles} niveles)" if niveles > 1 else "")
            Boton(info, texto, lambda: self._reclamar(logro), color=C["exito"], fuente=F["peque_negrita"],
                  padx=px(12), pady=px(5), image=gema(px(16)), compound="left").pack(anchor="w", pady=(px(8), px(0)))
        return t

    def _reclamar(self, logro):
        gemas = logros.reclamar(self.app.perfil, logro)
        self._despues_de_reclamar(gemas, f"{logro['nombre']}: +{gemas} gemas")

    def _reclamar_todo(self):
        gemas = sum(logros.reclamar(self.app.perfil, l) for l in logros.LOGROS)
        self._despues_de_reclamar(gemas, f"¡+{gemas} gemas reclamadas!")

    def _despues_de_reclamar(self, gemas, texto):
        if not gemas:
            return
        sonido.reproducir("logro")
        self.app.guardar()
        self._dibujar(f"{texto}  Ahora tienes {progreso.gemas(self.app.perfil)}.")


class PantallaCertificados(_Base):
    """Diplomas: uno por etapa, al aprobar los proyectos finales de todas sus secciones."""
    titulo = "Diplomas"
    subtitulo = "Un diploma por etapa"

    def __init__(self, app):
        super().__init__(app)
        fila = tk.Frame(self.cont, bg=C["fondo"])
        fila.pack(fill="x", pady=(px(0), px(8)))
        etiqueta(fila, "Niveles de referencia alineados a los temarios PCEP™, PCED™, PCAP™ y PCPP1™ (Python Institute).",
                 "peque", fg=C["suave"]).pack(side="left")
        boton_suave(fila, "Abrir carpeta", lambda: abrir_archivo(CERTIFICADOS),
                    fuente=F["peque_negrita"], padx=px(10), pady=px(5)).pack(side="right")
        rejilla = tk.Frame(self.cont, bg=C["fondo"])
        rejilla.pack(fill="x")
        for col in range(2):
            rejilla.columnconfigure(col, weight=1, uniform="c")
        for k, gran in enumerate(ETAPAS):
            self._tarjeta(rejilla, gran).grid(row=k // 2, column=k % 2, sticky="nsew", padx=px(6), pady=px(6))

    def _tarjeta(self, parent, gran):
        p = self.app.perfil
        dip = p["diplomas"].get(gran["id"])
        t = Tarjeta(parent, padding=14)
        color = gran["color"] if dip else C["bloqueado"]
        cv = tk.Canvas(t, width=px(300), height=px(170), bg=C["tarjeta"], highlightthickness=0)
        cv.pack()
        cv.create_rectangle(4, 4, 296, 166, fill="#FFFDF7", outline=color, width=max(3, px(5)))
        cv.create_rectangle(12, 12, 288, 158, outline="#E3B341")
        cv.create_text(150, 34, text="DIPLOMA", fill=color, font=(F["_familia"], fpt(15), "bold"))
        nombre = p["nombre"] if dip else "• • •"
        cv.create_text(150, 64, text=nombre, fill="#1F2340", font=(F["_familia"], fpt(15), "bold"))
        cv.create_text(150, 90, text=f"Etapa {gran['numero']}: {gran['titulo']}", fill="#666C8F",
                       font=(F["_familia"], fpt(9)))
        cv.create_rectangle(30, 104, 270, 126, fill=color, outline="")
        cv.create_text(150, 115, text=gran["nivel"]["nombre"], fill="#FFFFFF", font=(F["_familia"], fpt(8), "bold"))
        if dip:
            cv.create_text(150, 145, text=f"{dip['fecha']}  ·  Promedio {round(dip['nota'] * 100)} %  ·  {dip['codigo']}",
                           fill="#666C8F", font=(F["_familia"], fpt(8)))
        escalar_canvas(cv)

        # secciones de la etapa: cuáles ya tienen su proyecto aprobado
        lista = tk.Frame(t, bg=C["tarjeta"])
        lista.pack(fill="x", pady=(px(10), px(0)))
        for sec in secciones_de(gran):
            ok = progreso.proyecto_aprobado(p, sec["id"])
            etiqueta(lista, f"{'✓' if ok else '○'}  Sección {sec['numero']}: {sec['titulo']}", "peque_negrita" if ok
                     else "peque", fg=C["exito"] if ok else C["suave"], bg=C["tarjeta"]).pack(anchor="w")
        if dip:
            fila = tk.Frame(t, bg=C["tarjeta"])
            fila.pack(pady=(px(10), px(0)))
            Boton(fila, "Abrir diploma (PDF)", lambda: self._abrir(gran, dip), color=gran["color"],
                  fuente=F["peque_negrita"], padx=px(12), pady=px(6)).pack(side="left")
            boton_suave(fila, "Guardar una copia…", lambda: self._guardar(gran, dip), fuente=F["peque_negrita"],
                        padx=px(12), pady=px(6)).pack(side="left", padx=px(6))
        else:
            etiqueta(t, "Requiere el proyecto de cada sección.", "peque", fg=C["suave"],
                     bg=C["tarjeta"]).pack(anchor="w", pady=(px(8), px(0)))
        return t

    def _abrir(self, gran, dip):
        if not Path(dip["archivo"]).exists():  # si lo borraron, se vuelve a crear
            dip = certificado.generar(self.app.perfil, gran, dip["nota"])
            self.app.perfil["diplomas"][gran["id"]] = dip
            self.app.guardar()
        abrir_archivo(dip["archivo"])

    def _guardar(self, gran, dip):
        from .app import guardar_copia
        if not Path(dip["archivo"]).exists():  # si lo borraron, se vuelve a crear
            dip = certificado.generar(self.app.perfil, gran, dip["nota"])
            self.app.perfil["diplomas"][gran["id"]] = dip
            self.app.guardar()
        destino = guardar_copia(self, dip["archivo"])
        if destino:
            from tkinter import messagebox
            messagebox.showinfo(APP_NOMBRE, f"Diploma guardado en:\n{destino}", parent=self)


class PantallaZonaLibre(_Base):
    titulo = "Zona libre"
    subtitulo = "Programa libre"

    def __init__(self, app):
        super().__init__(app)
        etiqueta(self.cont, "El código se guarda automáticamente.", "normal", fg=C["suave"],
                 wraplength=760, justify="left").pack(anchor="w")
        self.editor = EditorCodigo(self.cont, app.perfil.get("zona_libre", ""), alto=13)
        self.editor.pack(fill="x", pady=px(10))
        fila = tk.Frame(self.cont, bg=C["fondo"])
        fila.pack(fill="x")
        self.btn = Boton(fila, "▶  Ejecutar", self._ejecutar, color=C["exito"])
        self.btn.pack(side="left", anchor="n")
        btn_pasos = boton_suave(fila, "Paso a paso", self._pasos, fuente=F["peque_negrita"])
        btn_pasos.pack(side="left", anchor="n", padx=(px(8), px(0)), pady=(px(4), px(0)))
        boton_suave(fila, "Exportar a .py", self._exportar, fuente=F["peque_negrita"]).pack(
            side="left", anchor="n", padx=(px(8), px(0)), pady=(px(4), px(0)))
        btn_borrar = boton_borrar(fila, self.editor)
        btn_borrar.pack(side="right", anchor="n", pady=(px(4), px(0)))
        ayuda(self.btn, lambda: ("Detiene tu programa" if self.programa else "Corre tu programa", "Ctrl+E"))
        ayuda(btn_pasos, ("Mira tu programa línea por línea", "Ctrl+P"))
        atajos_editor(self.editor, self.btn, btn_pasos, btn_borrar)
        caja = tk.Frame(fila, bg=C["fondo"])
        caja.pack(side="left", padx=px(16))
        etiqueta(caja, "Datos ya escritos para input() (opcional, uno por línea):", "peque",
                 fg=C["suave"]).pack(anchor="w")
        self.entrada = tk.Text(caja, height=3, width=34, font=F["mono_peque"], bd=0, highlightthickness=1,
                               highlightbackground=C["borde"], bg=C["tarjeta"], padx=px(8), pady=px(4))
        self.entrada.pack(anchor="w")
        # Terminal: la salida aparece mientras el programa corre y, cuando input() espera,
        # se escribe aquí mismo y se envía con Enter (como en Python).
        self.consola = Consola(self.cont, alto=8)
        self.consola.tag_configure("dato", foreground="#FFD166")
        self.consola.configure(insertbackground=C["consola_texto"])
        self.consola.pack(fill="x", pady=(px(10), px(2)))
        self.consola.mostrar([("Salida", "info")])
        self.aviso = etiqueta(self.cont, "Cuando tu programa pida un dato, escríbelo en la terminal y pulsa Enter.",
                              "peque", fg=C["suave"])
        for tecla, accion in (("<Key>", self._tecla), ("<Return>", self._enviar), ("<KP_Enter>", self._enviar)):
            self.consola.bind(tecla, accion)
        self.programa = None
        self.bind("<Destroy>", lambda e: e.widget is self and self._detener())
        self.editor.enfocar()

    def _ejecutar(self):
        if self.programa:          # el botón dice «Detener»
            self._detener()
            return
        from ..ejecutor import ProgramaTerminal
        self.al_salir()
        c = self.consola
        c.configure(state="normal", height=c.alto_min)
        c.delete("1.0", "end")
        c.mark_set("fin_salida", "1.0")
        c.mark_gravity("fin_salida", "left")   # lo que escribe la persona queda después de la marca
        self.programa = ProgramaTerminal(self.editor.obtener(), self.entrada.get("1.0", "end-1c"))
        self.btn.cambiar("■  Detener", C["error"])
        self.aviso.pack(anchor="w", pady=(px(0), px(6)))
        c.focus_set()
        self._leer()

    def _leer(self):
        if not self.programa or not self.consola.winfo_exists():
            return
        c, texto = self.consola, self.programa.leer()
        if texto:
            # Lo leído con input() llega entre \x01 y \x02: va en amarillo, como los datos.
            for i, trozo in enumerate(texto.replace("\x01", "\x02").split("\x02")):
                inicio = c.index("fin_salida")
                c.insert(inicio, trozo, "dato" if i % 2 else ())
                c.mark_set("fin_salida", f"{inicio} + {len(trozo)} chars")
            lineas = int(c.index("end-1c").split(".")[0])
            c.configure(height=max(c.alto_min, min(c.MAXIMO, lineas)))
            c.see("end")
        if self.programa.termino() and not texto:
            self._terminar()
            return
        self.after(40, self._leer)

    def _terminar(self):
        c, res = self.consola, self.programa.resultado()
        detenido = self.programa.detenido
        self.programa = None
        c.delete("fin_salida", "end")   # lo que quedó escrito sin enviar
        salto = "\n" if c.get("1.0", "end-1c") and not c.get("end-2c", "end-1c") == "\n" else ""
        if detenido:
            c.insert("end", salto + "(programa detenido)", "info")
        elif not res.ok:
            c.insert("end", salto + res.mensaje_error(), "error")
        elif not c.get("1.0", "end-1c"):
            c.insert("end", "(sin salida)", "info")
        c.configure(state="disabled")
        c.see("end")
        self.btn.cambiar("▶  Ejecutar", C["exito"])
        self.aviso.pack_forget()

    def _detener(self):
        if self.programa:
            self.programa.detener()   # _leer() ve que terminó y cierra la terminal

    def _tecla(self, e):
        """Solo se escribe después de la salida del programa, y solo mientras corre."""
        if not self.programa:
            return None   # la terminal está bloqueada (solo se puede seleccionar y copiar)
        c = self.consola
        if e.keysym in ("Left", "Right", "Up", "Down", "Home", "End", "Prior", "Next") or not (e.char or e.keysym in ("BackSpace", "Delete")):
            return None
        if c.tag_ranges("sel") and c.compare("sel.first", "<", "fin_salida"):
            c.tag_remove("sel", "1.0", "end")
        if c.compare("insert", "<", "fin_salida"):
            c.mark_set("insert", "end-1c")
        if e.keysym == "BackSpace" and c.compare("insert", "<=", "fin_salida"):
            return "break"
        return None

    def _enviar(self, _e=None):
        if self.programa:
            c = self.consola
            linea = c.get("fin_salida", "end-1c")
            c.delete("fin_salida", "end")
            self.programa.escribir(linea.replace("\n", " "))
        return "break"

    def _pasos(self):
        from .pasoapaso import ventana_pasos
        self.al_salir()
        ventana_pasos(self, self.editor.obtener(), self.entrada.get("1.0", "end-1c"))

    def _exportar(self):
        """Guarda el código como .py para usarlo fuera de la app (por ejemplo en VS Code)."""
        from tkinter import filedialog, messagebox
        from ..exportar import preparar
        self.al_salir()
        destino = filedialog.asksaveasfilename(parent=self, title="Exportar tu programa",
                                               initialdir=str(carpeta_inicio()), initialfile="mi_programa.py",
                                               defaultextension=".py", filetypes=[("Programa de Python", "*.py")])
        if not destino:
            return
        try:
            Path(destino).write_text(preparar(self.editor.obtener()), encoding="utf-8")
        except OSError as e:
            messagebox.showerror(APP_NOMBRE, f"No se pudo exportar:\n{e}", parent=self)
            return
        messagebox.showinfo(APP_NOMBRE, f"Programa guardado en:\n{destino}", parent=self)

    def al_salir(self):
        self.app.perfil["zona_libre"] = self.editor.obtener()
        self._detener()

    def _volver(self):
        self.al_salir()
        self.app.guardar()
        super()._volver()


class PantallaAjustes(_Base):
    titulo = "Ajustes"

    def __init__(self, app):
        super().__init__(app)
        aj = app.perfil["ajustes"]
        t = Tarjeta(self.cont, padding=20)
        t.pack(fill="x")
        self.ligero = tk.BooleanVar(value=aj.get("ligero", False))
        self.grande = tk.BooleanVar(value=aj.get("letra_grande", False))
        self.sonido = tk.BooleanVar(value=aj.get("sonido", True))
        self.oscuro = tk.BooleanVar(value=aj.get("oscuro", False))
        self.guardar_leccion = tk.BooleanVar(value=aj.get("guardar_leccion", True))
        self.atajos = tk.BooleanVar(value=aj.get("atajos", True))
        for var, texto, ayuda in (
                (self.sonido, "Sonidos", ""),
                (self.guardar_leccion, "Guardar el avance de las lecciones",
                 "Si la app se cierra en medio de una lección, al abrir tu perfil sigues en la misma pregunta."),
                (self.atajos, "Atajos de teclado en el editor",
                 "Para ejecutar, ver el paso a paso y borrar el código sin usar el mouse."),
                (self.oscuro, "Modo oscuro", "Colores oscuros, más cómodos de noche."),
                (self.ligero, "Modo ligero", "Sin animaciones. Ideal para computadoras lentas."),
                (self.grande, "Letra grande", "Textos más grandes.")):
            tk.Checkbutton(t, text=texto, variable=var, command=self._guardar, font=F["negrita"],
                           bg=C["tarjeta"], fg=C["texto"], activebackground=C["tarjeta"],
                           selectcolor=C["tarjeta"], highlightthickness=0, bd=0).pack(anchor="w")
            if ayuda:
                etiqueta(t, ayuda, "peque", fg=C["suave"]).pack(anchor="w", padx=px(26), pady=(px(0), px(10)))
            else:
                tk.Frame(t, bg=C["tarjeta"], height=px(10)).pack()

        t2 = Tarjeta(self.cont, padding=20)
        t2.pack(fill="x", pady=px(12))
        etiqueta(t2, "Perfil", "subtitulo").pack(anchor="w")
        etiqueta(t2, f"Perfil: {app.perfil['nombre']}.", "normal", fg=C["suave"]).pack(anchor="w", pady=(px(0), px(8)))
        fila_p = tk.Frame(t2, bg=C["tarjeta"])
        fila_p.pack(anchor="w")
        boton_suave(fila_p, "Cambiar de perfil", self._cambiar).pack(side="left")
        boton_suave(fila_p, "Exportar mi progreso", lambda: exportar_perfil(self, self.app.perfil)).pack(
            side="left", padx=px(8))
        boton_suave(fila_p, "Importar progreso", self._importar).pack(side="left")
        etiqueta(t2, "Para llevar tu avance a otra computadora: exporta aquí e importa allá.", "peque",
                 fg=C["suave"]).pack(anchor="w", pady=(px(8), px(0)))

        t3 = Tarjeta(self.cont, padding=20)
        t3.pack(fill="x")
        etiqueta(t3, f"{APP_NOMBRE} {VERSION}", "subtitulo").pack(anchor="w")
        etiqueta(t3, "Datos guardados en:", "peque", fg=C["suave"]).pack(anchor="w")
        etiqueta(t3, str(DATOS), "mono_peque").pack(anchor="w", pady=(px(0), px(8)))
        boton_suave(t3, "Abrir carpeta de datos", lambda: abrir_archivo(DATOS),
                    fuente=F["peque_negrita"]).pack(anchor="w")

    def _importar(self):
        from tkinter import messagebox
        perfil = importar_perfil(self.app, self)
        if perfil:
            messagebox.showinfo(APP_NOMBRE, f"Listo: se importó el progreso de «{perfil['nombre']}».", parent=self)
            self.app.usar_perfil(perfil)

    def _guardar(self):
        aj = self.app.perfil["ajustes"]
        aj["ligero"] = self.ligero.get()
        aj["letra_grande"] = self.grande.get()
        aj["sonido"] = self.sonido.get()
        aj["guardar_leccion"] = self.guardar_leccion.get()
        aj["atajos"] = self.atajos.get()
        from .widgets import ATAJOS
        ATAJOS[0] = aj["atajos"]
        cambio_color = aj.get("oscuro", False) != self.oscuro.get()
        aj["oscuro"] = self.oscuro.get()
        self.app.aplicar_ajustes()
        if cambio_color:
            self.app.guardar()
            self.app.ir("PantallaAjustes")   # se vuelve a dibujar con los colores nuevos
            return
        if aj["sonido"]:
            sonido.reproducir("correcto")  # para que se escuche cómo suena
        self.app.guardar()

    def _cambiar(self):
        self.app.guardar()
        self.app.ir_perfiles()


class PantallaLibrerias(_Base):
    """Se muestra al entrar a las etapas de NumPy/Pandas si faltan las librerías."""
    titulo = "Herramientas de ciencia de datos"

    def __init__(self, app, continuar, etapa=None):
        super().__init__(app)
        self.continuar = continuar
        self.etapa = etapa
        self._tarea = None
        t = Tarjeta(self.cont, padding=24)
        t.pack(fill="x")
        etiqueta(t, "NumPy y Pandas", "titulo").pack(anchor="w")
        etiqueta(t, "No vienen con Python: se instalan una vez.", "normal", fg=C["suave"], wraplength=700,
                 justify="left").pack(anchor="w", pady=(px(6), px(4)))
        etiqueta(t, "• Internet · ~140 MB · 1 a 5 min\n• Solo dentro de la carpeta de PyAventura, sin contraseña",
                 "peque", fg=C["suave"], justify="left").pack(anchor="w", pady=(px(0), px(14)))
        self.btn = Boton(t, "Instalar NumPy y Pandas", self._instalar, color=C["exito"])
        self.btn.pack(anchor="w")
        self.estado = etiqueta(t, "", "negrita", wraplength=700, justify="left")
        self.estado.pack(anchor="w", pady=(px(12), px(0)))
        self.barra = BarraProgreso(t, alto=10, color=C["primario"], ancho=300)

        t2 = Tarjeta(self.cont, padding=18)
        t2.pack(fill="x", pady=px(12))
        etiqueta(t2, "¿Sin internet en clase?", "subtitulo").pack(anchor="w")
        etiqueta(t2, "Comando para la terminal:", "peque", fg=C["suave"],
                 wraplength=700, justify="left").pack(anchor="w", pady=(px(2), px(6)))
        cmd = tk.Entry(t2, font=F["mono_peque"], bd=0, bg=C["codigo_fondo"], fg=C["codigo_texto"],
                       readonlybackground=C["codigo_fondo"], highlightthickness=0)
        cmd.insert(0, librerias.COMANDO_MANUAL)
        cmd.configure(state="readonly")
        cmd.pack(fill="x", ipady=px(6))
        boton_suave(t2, "Ya las instalé: comprobar", self._comprobar, fuente=F["peque_negrita"]).pack(
            anchor="w", pady=(px(10), px(0)))

        if etapa and not progreso.etapa_omitida(app.perfil, etapa["id"]):
            t3 = Tarjeta(self.cont, padding=18)
            t3.pack(fill="x")
            etiqueta(t3, "¿No puedes instalarlas ahora?", "subtitulo").pack(anchor="w")
            etiqueta(t3, f"Puedes omitir la Sección {etapa['numero']} y seguir con la siguiente. Cuando "
                     "las instales, vuelve a hacerla: el diploma de la etapa la necesita.", "peque",
                     fg=C["suave"], wraplength=700, justify="left").pack(anchor="w", pady=(px(2), px(10)))
            boton_suave(t3, f"Omitir la Sección {etapa['numero']} por ahora", self._omitir,
                        fuente=F["peque_negrita"]).pack(anchor="w")

    def _instalar(self):
        self.btn.activar(False)
        self.btn.cambiar("Instalando...")
        self.estado.configure(text="Instalando...",
                              fg=C["suave"])
        self.barra.pack(anchor="w", pady=(px(8), px(0)))
        resultado = []
        threading.Thread(target=lambda: resultado.append(librerias.instalar()), daemon=True).start()
        self._esperar(resultado, 0)

    def _esperar(self, resultado, paso):
        if not self.winfo_exists():
            return
        if not resultado:
            # barra «indeterminada» barata: un vaivén cada 120 ms
            self.barra.poner(abs((paso % 40) - 20) / 20)
            self._tarea = self.after(120, self._esperar, resultado, paso + 1)
            return
        ok, msg = resultado[0]
        self.barra.pack_forget()
        if ok:
            self.estado.configure(text=msg, fg=C["exito"])
            self.btn.cambiar("¡Empezar!", C["exito"], self.continuar)
            self.btn.activar(True)
        else:
            self.estado.configure(text="No se pudo instalar:\n" + msg, fg=C["error"])
            self.btn.cambiar("Reintentar", C["exito"])
            self.btn.activar(True)

    def _omitir(self):
        progreso.omitir(self.app.perfil, self.etapa["id"])
        progreso.guardar(self.app.perfil)
        self.app.ir_inicio()

    def _comprobar(self):
        if librerias.disponibles():
            self.continuar()
        else:
            self.estado.configure(text="NumPy y Pandas no encontrados.", fg=C["error"])

    def al_enter(self):
        if self.btn.activo:
            self.btn._clic()

    def destroy(self):
        if self._tarea:
            self.after_cancel(self._tarea)
        super().destroy()
