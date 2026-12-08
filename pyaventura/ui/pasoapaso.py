"""Visor PASO A PASO: muestra el código con la línea que sigue resaltada, las
variables en ese momento y lo que el programa lleva impreso."""
import tkinter as tk

from ..config import C
from ..ejecutor import en_segundo_plano
from ..rastreo import describir, rastrear, vista
from .widgets import F, Consola, boton_suave, etiqueta, px, resaltar

LINEA_ACTUAL, LINEA_ANTERIOR = "#5C4B12", "#2E3150"


class VisorPasos(tk.Frame):
    def __init__(self, parent, codigo, resultado, datos, bg=None):
        bg = bg or C["fondo"]
        super().__init__(parent, bg=bg)
        self.codigo, self.res, self.pasos = codigo, resultado, datos["pasos"]
        self.salida_total = datos["salida"]
        self.vista = vista(self.pasos)   # (paso, sub-paso del cálculo o None)
        self.i = 0
        if not self.pasos:
            etiqueta(self, "No se pudo ejecutar paso a paso.\n" + resultado.mensaje_error(), "normal",
                     fg=C["error"], bg=bg, justify="left").pack(anchor="w")
            return

        controles = tk.Frame(self, bg=bg)
        controles.pack(fill="x")
        for texto, accion in (("⏮", self.primero), ("◀  Anterior", self.anterior),
                              ("Siguiente  ▶", self.siguiente), ("⏭", self.ultimo)):
            boton_suave(controles, texto, accion, fuente=F["peque_negrita"], padx=px(12),
                        pady=px(6)).pack(side="left", padx=(px(0), px(6)))
        self.lbl_paso = etiqueta(controles, "", "negrita", fg=C["suave"], bg=bg)
        self.lbl_paso.pack(side="left", padx=px(10))
        self.escala = tk.Scale(self, from_=1, to=len(self.vista), orient="horizontal", showvalue=False,
                               command=lambda v: self.ir(int(float(v)) - 1), bg=bg, highlightthickness=0,
                               troughcolor=C["borde"], bd=0, sliderlength=px(24))
        self.escala.pack(fill="x", pady=(px(6), px(2)))
        self.lbl_desc = etiqueta(self, "", "subtitulo", fg=C["primario"], bg=bg, justify="left")
        self.lbl_desc.pack(anchor="w", pady=(px(2), px(8)))

        # Cálculo de las operaciones combinadas, una por vez.
        self.calculo = None
        mas_largo = max((len(p.get("d") or []) for p in self.pasos), default=0)
        if mas_largo:
            etiqueta(self, "Cálculo de la línea", "peque_negrita", fg=C["suave"], bg=bg).pack(anchor="w")
            self.calculo = tk.Text(self, height=min(5, mas_largo), bg=C["tarjeta"], fg=C["texto"], font=F["mono"],
                                   bd=0, padx=px(12), pady=px(6), highlightthickness=1,
                                   highlightbackground=C["borde"], wrap="none", cursor="arrow")
            self.calculo.tag_configure("hecho", foreground=C["suave"])
            self.calculo.tag_configure("actual", background=C["primario_claro"], foreground=C["primario"])
            self.calculo.tag_configure("vacio", foreground=C["suave"], font=F["peque"])
            self.calculo.pack(fill="x", pady=(px(2), px(10)))

        medio = tk.Frame(self, bg=bg)
        medio.pack(fill="both", expand=True)
        lineas = codigo.split("\n")
        ancho = max(24, min(70, max(len(l) for l in lineas) + 6))
        # Todas las líneas del programa a la vista (la ventana se desplaza si no caben).
        self.texto = tk.Text(medio, height=min(60, len(lineas)), width=ancho, bg=C["codigo_fondo"],
                             fg=C["codigo_texto"], font=F["mono"], bd=0, padx=px(10), pady=px(10),
                             highlightthickness=0, wrap="none", cursor="arrow")
        self.texto.insert("1.0", "\n".join(f"{n:>3}  {l}" for n, l in enumerate(lineas, 1)))
        resaltar(self.texto)
        self.texto.tag_configure("numero_linea", foreground=C["editor_nums"])
        for n in range(1, len(lineas) + 1):
            self.texto.tag_add("numero_linea", f"{n}.0", f"{n}.4")
        self.texto.tag_configure("actual", background=LINEA_ACTUAL)
        self.texto.tag_configure("anterior", background=LINEA_ANTERIOR)
        self.texto.tag_raise("sel")
        self.texto.configure(state="disabled")
        self.texto.pack(side="left", fill="both", anchor="n")

        lado = tk.Frame(medio, bg=bg)
        lado.pack(side="left", fill="both", expand=True, padx=(px(14), px(0)))
        etiqueta(lado, "Variables", "peque_negrita", fg=C["suave"], bg=bg).pack(anchor="w")
        self.vars = tk.Text(lado, height=10, width=34, bg=C["tarjeta"], fg=C["texto"], font=F["mono_peque"],
                            bd=0, padx=px(10), pady=px(8), highlightthickness=1,
                            highlightbackground=C["borde"], wrap="word", cursor="arrow")
        self.vars.tag_configure("nombre", foreground=C["primario"], font=F["mono_peque"])
        self.vars.tag_configure("cambio", background=C["exito_claro"], foreground=C["exito_texto"])
        self.vars.tag_configure("titulo", foreground=C["suave"])
        self.vars.pack(fill="both", expand=True)

        etiqueta(self, "Salida hasta este paso", "peque_negrita", fg=C["suave"], bg=bg).pack(
            anchor="w", pady=(px(10), px(2)))
        self.consola = Consola(self, alto=4)
        self.consola.pack(fill="x")
        if datos.get("cortado"):
            etiqueta(self, f"Se muestran los primeros {len(self.pasos) - 1} pasos.", "peque",
                     fg=C["suave"], bg=bg).pack(anchor="w", pady=(px(4), px(0)))
        self.ir(0)

    # ── navegación ───────────────────────────────────────────────────────
    def ir(self, i):
        if not self.pasos:
            return
        self.i = max(0, min(len(self.vista) - 1, i))
        n, sub = self.vista[self.i]
        paso = self.pasos[n]
        previo = self.pasos[n - 1] if n else None
        self.lbl_paso.configure(text=f"Paso {self.i + 1} de {len(self.vista)}")
        if int(float(self.escala.get())) != self.i + 1:
            self.escala.set(self.i + 1)
        ultimo = n == len(self.pasos) - 1
        if ultimo and not self.res.ok:
            linea = f" en la línea {self.res.linea}" if self.res.linea else ""
            self.lbl_desc.configure(text=f"Error{linea}: {self.res.error}", fg=C["error"])
        elif sub:
            total = len(paso["d"]) - 1
            self.lbl_desc.configure(text=f"Línea {paso['l']}: se calcula una parte ({sub} de {total}).",
                                    fg=C["primario"])
        else:
            self.lbl_desc.configure(text=describir(paso, previo), fg=C["primario"])
        self._mostrar_calculo(paso, sub or 0)

        self.texto.configure(state="normal")
        self.texto.tag_remove("actual", "1.0", "end")
        self.texto.tag_remove("anterior", "1.0", "end")
        if previo and previo["l"] and previo["l"] != paso["l"]:
            self.texto.tag_add("anterior", f"{previo['l']}.0", f"{previo['l']}.end+1c")
        marcada = paso["l"] or (self.res.linea and int(self.res.linea) if ultimo and not self.res.ok else None)
        if marcada:
            self.texto.tag_add("actual", f"{marcada}.0", f"{marcada}.end+1c")
            self.texto.see(f"{marcada}.0")
            self.after_idle(lambda m=marcada: self._seguir_linea(m))
        self.texto.configure(state="disabled")

        self.vars.configure(state="normal")
        self.vars.delete("1.0", "end")
        antes = {}
        if previo and previo["f"] == paso["f"]:
            antes = previo["v"]
        self._bloque(paso["v"], antes, f"En {paso['f']}()" if paso["f"] else "")
        if paso.get("g"):
            self._bloque(paso["g"], previo.get("g", {}) if previo else {}, "Del programa")
        if not paso["v"] and not paso.get("g"):
            self.vars.insert("end", "(todavía no hay variables)", "titulo")
        self.vars.configure(state="disabled")

        salida = self.salida_total[:paso["o"]]
        partes = [(salida or "(sin salida todavía)", None if salida else "info")]
        if ultimo and not self.res.ok:
            partes.append(("\n" + self.res.mensaje_error(), "error"))
        self.consola.mostrar(partes)

    def _bloque(self, variables, antes, titulo):
        if titulo:
            self.vars.insert("end", titulo + "\n", "titulo")
        for k, v in variables.items():
            self.vars.insert("end", k, "nombre")
            self.vars.insert("end", " = ")
            self.vars.insert("end", v + "\n", "cambio" if antes and antes.get(k) != v else ())

    def _seguir_linea(self, linea):
        """Si la ventana se desplaza, la mueve para que la línea actual quede a la vista."""
        zona = self.master
        while zona is not None and not (hasattr(zona, "canvas") and hasattr(zona, "interior")):
            zona = zona.master
        caja = self.texto.bbox(f"{linea}.0") if self.winfo_exists() else None
        if zona is None or caja is None:
            return
        y = self.texto.winfo_rooty() - zona.interior.winfo_rooty() + caja[1]
        alto_vista, alto_total = zona.canvas.winfo_height(), max(1, zona.interior.winfo_height())
        arriba = zona.canvas.canvasy(0)
        margen = px(60)
        if y < arriba + margen or y > arriba + alto_vista - margen:
            zona.canvas.yview_moveto(max(0, (y - alto_vista / 3) / alto_total))

    def _mostrar_calculo(self, paso, sub):
        if not self.calculo:
            return
        c = self.calculo
        c.configure(state="normal")
        c.delete("1.0", "end")
        d = paso.get("d")
        if not d:
            c.insert("end", "Esta línea no tiene operaciones para desglosar.", "vacio")
        else:
            for k in range(sub + 1):
                flecha = "   " if k == 0 else "→  "
                c.insert("end", flecha + d[k] + ("\n" if k < sub else ""), "actual" if k == sub else "hecho")
            c.see("end")
        c.configure(state="disabled")

    def siguiente(self):
        self.ir(self.i + 1)

    def anterior(self):
        self.ir(self.i - 1)

    def primero(self):
        self.ir(0)

    def ultimo(self):
        self.ir(len(self.vista) - 1)


def _activar(visor):
    """Las flechas del teclado mueven el visor activo de la ventana (el último que se
    cargó o sobre el que está el mouse)."""
    win = visor.winfo_toplevel()
    win._visor_activo = visor
    visor.bind("<Enter>", lambda e=None: setattr(win, "_visor_activo", visor), add="+")
    if getattr(win, "_flechas", False):
        return
    win._flechas = True

    def mover(accion):
        v = getattr(win, "_visor_activo", None)
        if v is not None and v.winfo_exists() and v.pasos:
            getattr(v, accion)()
        return "break"

    for tecla, accion in (("<Right>", "siguiente"), ("<Left>", "anterior"), ("<Home>", "primero"), ("<End>", "ultimo")):
        win.bind(tecla, lambda e=None, a=accion: mover(a))


def cargar_visor(contenedor, codigo, entrada="", bg=None, al_listo=None):
    """Ejecuta el código paso a paso en segundo plano y pone el visor en `contenedor`."""
    bg = bg or C["fondo"]
    aviso = etiqueta(contenedor, "Ejecutando paso a paso...", "normal", fg=C["suave"], bg=bg)
    aviso.pack(anchor="w")

    def listo(r):
        if not contenedor.winfo_exists():
            return
        aviso.destroy()
        if not isinstance(r, tuple):
            etiqueta(contenedor, "No se pudo ejecutar paso a paso.", "normal", fg=C["error"], bg=bg).pack(anchor="w")
            return
        res, datos = r
        visor = VisorPasos(contenedor, codigo, res, datos, bg=bg)
        visor.pack(fill="both", expand=True)
        _activar(visor)
        if al_listo:
            al_listo(visor)

    en_segundo_plano(contenedor, rastrear, listo, codigo, entrada)


def ventana_pasos(parent, codigo, entrada="", titulo="Paso a paso"):
    """Abre una ventana con el visor. Flechas ← → para moverse. Hay una sola a la vez:
    abrir otra cierra la anterior."""
    from .widgets import ATAJOS, VENTANA_PASOS
    if VENTANA_PASOS[0] is not None and VENTANA_PASOS[0].winfo_exists():
        VENTANA_PASOS[0].destroy()
    win = tk.Toplevel(parent)
    VENTANA_PASOS[0] = win
    win.title(titulo)
    win.configure(bg=C["fondo"])
    win.transient(parent.winfo_toplevel())
    ancho, alto = min(px(1060), win.winfo_screenwidth() - 60), min(px(700), win.winfo_screenheight() - 100)
    win.geometry(f"{ancho}x{alto}")
    from .widgets import Desplazable
    zona = Desplazable(win)
    zona.pack(fill="both", expand=True)
    cuerpo = tk.Frame(zona.interior, bg=C["fondo"], padx=px(18), pady=px(14))
    cuerpo.pack(fill="both", expand=True)
    if entrada:
        etiqueta(cuerpo, "Entrada: " + entrada.strip().replace("\n", ", "), "peque", fg=C["suave"]).pack(anchor="w")

    cargar_visor(cuerpo, codigo, entrada)
    win.bind("<Escape>", lambda e=None: win.destroy())
    for tecla in ("<Control-p>", "<Control-P>"):   # el mismo atajo que la abrió, la cierra
        win.bind(tecla, lambda e=None: (win.destroy(), "break")[1] if ATAJOS[0] else None)
    win.focus_set()
    return win
