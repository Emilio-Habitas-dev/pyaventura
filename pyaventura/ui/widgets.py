"""Componentes visuales reutilizables. Todo es Tkinter puro: dibujos
vectoriales simples, sin imágenes pesadas ni efectos costosos."""
import re
import time
import tkinter as tk
import tkinter.font as tkfont

from .. import sonido
from ..config import C, SINTAXIS

F = {}  # fuentes con nombre; se crean en crear_fuentes()

# ── Escala según la pantalla ──────────────────────────────────────────────
# Diseño base: 1280×800. En pantallas más grandes todo crece en proporción
# (letras, botones, dibujos) y en las más chicas se reduce un poco.
ANCHO_BASE, ALTO_BASE = 1280, 800
ESCALA = 1.0


def configurar_escala(root):
    """Calcula ESCALA a partir del tamaño de la pantalla. Además fija la
    conversión puntos→píxeles de Tk (96 ppp) para que las letras escalen igual
    que el resto, también en pantallas de alta densidad (HiDPI)."""
    global ESCALA
    root.tk.call("tk", "scaling", 96 / 72)
    ancho, alto = root.winfo_screenwidth(), root.winfo_screenheight()
    ESCALA = max(0.85, min(2.5, min(ancho / ANCHO_BASE, alto / ALTO_BASE)))
    return ESCALA


def px(n):
    """Convierte píxeles del diseño base a píxeles reales."""
    return int(round(n * ESCALA))


def fpt(n):
    """Tamaño de letra escalado, para fuentes de dibujos en Canvas."""
    return max(7, int(round(n * ESCALA)))


def escalar_canvas(cv):
    """Dibuja a tamaño base y luego escala todo el lienzo de una vez."""
    if ESCALA != 1.0:
        cv.scale("all", 0, 0, ESCALA, ESCALA)


def _familia(root, candidatas, defecto):
    disponibles = set(tkfont.families(root))
    return next((f for f in candidatas if f in disponibles), defecto)


def crear_fuentes(root, escala=1.0):
    if "_familia" not in F:
        F["_familia"] = _familia(root, ["Nunito", "Segoe UI", "Ubuntu", "Noto Sans", "DejaVu Sans",
                                        "Helvetica", "Arial"], "TkDefaultFont")
        F["_mono"] = _familia(root, ["Cascadia Mono", "Consolas", "Ubuntu Mono", "DejaVu Sans Mono",
                                     "Noto Mono", "Courier New"], "TkFixedFont")
    tamanos = {"enorme": (30, "bold"), "titulo": (22, "bold"), "subtitulo": (16, "bold"),
               "boton": (12, "bold"), "normal": (12, "normal"), "negrita": (12, "bold"),
               "peque": (10, "normal"), "peque_negrita": (10, "bold"), "mono": (12, "normal"),
               "mono_peque": (11, "normal")}
    for nombre, (tam, peso) in tamanos.items():
        familia = F["_mono"] if nombre.startswith("mono") else F["_familia"]
        size = max(8, round(tam * escala * ESCALA))
        if nombre in F:
            F[nombre].configure(size=size)  # los widgets se actualizan solos
        else:
            F[nombre] = tkfont.Font(root, family=familia, size=size, weight=peso)


def mezclar(color, otro="#000000", t=0.15):
    a = [int(color[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(otro[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in zip(a, b))


class Boton(tk.Label):
    """Botón plano y redondeado a la vista, ligero y consistente en todos los SO."""

    def __init__(self, parent, texto, comando=None, color=None, fg="#FFFFFF", fuente=None,
                 padx=None, pady=None, **kw):
        self.color = color or C["primario"]
        self.fg = fg
        self.comando = comando
        self.activo = True
        super().__init__(parent, text=texto, bg=self.color, fg=fg, font=fuente or F["boton"],
                         padx=px(18) if padx is None else padx,
                         pady=px(9) if pady is None else pady, cursor="hand2", **kw)
        self.bind("<Button-1>", self._clic)
        self.bind("<Enter>", lambda e=None: self.activo and self.configure(bg=mezclar(self.color)))
        self.bind("<Leave>", lambda e=None: self.activo and self.configure(bg=self.color))

    def _clic(self, _e=None):
        if getattr(self.winfo_toplevel(), "cambiando", False):
            return   # clic hecho mientras la app cambiaba de pantalla
        if self.activo and self.comando:
            sonido.reproducir("clic")
            self.comando()

    def activar(self, si=True):
        self.activo = si
        self.configure(bg=self.color if si else C["bloqueado"], fg=self.fg if si else "#FFFFFF",
                       cursor="hand2" if si else "arrow")

    def cambiar(self, texto=None, color=None, comando=None):
        if texto is not None:
            self.configure(text=texto)
        if color is not None:
            self.color = color
            self.configure(bg=color)
        if comando is not None:
            self.comando = comando


def boton_suave(parent, texto, comando, **kw):
    return Boton(parent, texto, comando, color=C["primario_claro"], fg=C["primario"], **kw)


def boton_borrar(parent, editor, inicial=""):
    """«Borrar código»: deja el editor como al empezar (`inicial` puede ser una función).
    Durante unos segundos el botón ofrece «Deshacer», por si fue sin querer.
    boton.borrar() y boton.deshacer() sirven también para los atajos de teclado."""
    tarea, anterior = [], []

    def volver():
        tarea.clear()
        anterior.clear()
        if boton.winfo_exists():
            boton.cambiar("Borrar código", comando=borrar)

    def borrar():
        actual, nuevo = editor.obtener(), inicial() if callable(inicial) else inicial
        if actual == nuevo:
            return
        editor.poner(nuevo)
        editor.enfocar()
        if tarea:
            boton.after_cancel(tarea.pop())
        anterior[:] = [actual]
        boton.cambiar("↶  Deshacer", comando=deshacer)
        tarea.append(boton.after(6000, volver))

    def deshacer():
        """Devuelve el código borrado. False si no había nada que deshacer."""
        if not anterior:
            return False
        editor.poner(anterior[0])
        editor.enfocar()
        if tarea:
            boton.after_cancel(tarea.pop())
        volver()
        return True

    boton = boton_suave(parent, "Borrar código", borrar, fuente=F["peque_negrita"])
    boton.borrar, boton.deshacer = borrar, deshacer
    ayuda(boton, lambda: ("Recupera el código borrado", "Ctrl+Z") if anterior
          else ("Deja el código como al empezar", "Ctrl+Supr"))
    return boton


# ── Atajos de teclado del editor y ayudas al pasar el mouse ──────────────
ATAJOS = [True]           # se apagan en Ajustes (app.aplicar_ajustes)
VENTANA_PASOS = [None]    # la ventana de paso a paso abierta (pasoapaso.ventana_pasos)


def atajos_editor(editor, ejecutar=None, pasos=None, borrar=None):
    """Ctrl+E ejecuta, Ctrl+P abre el paso a paso, Ctrl+Supr borra el código y Ctrl+Z,
    justo después de borrarlo, lo recupera (si no, Ctrl+Z deshace como siempre).
    ejecutar/pasos: botones; borrar: el de boton_borrar."""
    def accion(funcion):
        def manejar(_e=None):
            if not ATAJOS[0] or funcion is None:
                return None
            funcion()
            return "break"
        return manejar

    def pulsar(boton):
        return (lambda: boton.activo and boton._clic()) if boton else None

    def alternar_pasos():
        """Ctrl+P abre el paso a paso; si ya está abierto, lo cierra."""
        if VENTANA_PASOS[0] is not None and VENTANA_PASOS[0].winfo_exists():
            VENTANA_PASOS[0].destroy()
        else:
            pulsar(pasos)()

    def deshacer(_e=None):
        if ATAJOS[0] and borrar is not None and borrar.deshacer():
            return "break"
        return None

    for teclas, manejar in ((("<Control-e>", "<Control-E>"), accion(pulsar(ejecutar))),
                            (("<Control-p>", "<Control-P>"), accion(alternar_pasos if pasos else None)),
                            (("<Control-Delete>", "<Control-KP_Delete>"), accion(borrar.borrar if borrar else None)),
                            (("<Control-z>", "<Control-Z>"), deshacer)):
        for tecla in teclas:
            editor.texto.bind(tecla, manejar)


def ayuda(widget, texto):
    """Al dejar el mouse sobre `widget` aparece una ayuda breve. `texto` es un texto o
    (descripción, atajo), o una función que devuelve uno de los dos. El atajo solo se
    muestra si los atajos de teclado están activados."""
    estado = {"tarea": None, "ventana": None}

    def mostrar():
        estado["tarea"] = None
        valor = texto() if callable(texto) else texto
        descripcion, atajo = valor if isinstance(valor, tuple) else (valor, None)
        if atajo and ATAJOS[0]:
            descripcion = f"{descripcion} · {atajo}"
        v = tk.Toplevel(widget)
        v.wm_overrideredirect(True)
        v.attributes("-topmost", True)
        tk.Label(v, text=descripcion, font=F["peque"], bg=C["texto"], fg=C["fondo"],
                 padx=px(8), pady=px(4)).pack()
        v.update_idletasks()
        x = widget.winfo_rootx() + (widget.winfo_width() - v.winfo_width()) // 2
        y = widget.winfo_rooty() + widget.winfo_height() + px(6)
        v.geometry(f"+{max(0, x)}+{y}")
        estado["ventana"] = v

    def entrar(_e=None):
        ocultar()
        estado["tarea"] = widget.after(500, mostrar)

    def ocultar(_e=None):
        if estado["tarea"]:
            widget.after_cancel(estado["tarea"])
            estado["tarea"] = None
        if estado["ventana"]:
            estado["ventana"].destroy()
            estado["ventana"] = None

    widget.bind("<Enter>", entrar, add="+")
    widget.bind("<Leave>", ocultar, add="+")
    widget.bind("<ButtonPress>", ocultar, add="+")
    widget.bind("<Destroy>", ocultar, add="+")


class Tarjeta(tk.Frame):
    def __init__(self, parent, padding=16, borde=None, bg=None, **kw):
        borde, bg = borde or C["borde"], bg or C["tarjeta"]
        super().__init__(parent, bg=bg, highlightbackground=borde, highlightthickness=1,
                         padx=px(padding), pady=px(padding), **kw)


class Desplazable(tk.Frame):
    """Marco con barra de desplazamiento vertical y rueda del ratón."""

    def __init__(self, parent, bg=None):
        bg = bg or C["fondo"]
        super().__init__(parent, bg=bg)
        self.canvas = tk.Canvas(self, bg=bg, highlightthickness=0, bd=0)
        self.barra = tk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        self.interior = tk.Frame(self.canvas, bg=bg)
        self._ventana = self.canvas.create_window(0, 0, window=self.interior, anchor="nw")
        self.canvas.configure(yscrollcommand=self.barra.set)
        self.canvas.pack(side="left", fill="both", expand=True)
        self.barra.pack(side="right", fill="y")
        self.interior.bind("<Configure>",
                           lambda e=None: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.bind("<Configure>", self._ajustar_ancho)
        # Una sola vinculación global que se reemplaza (no se acumula).
        self.bind("<Enter>", self._tomar_rueda)
        self._tomar_rueda()

    def _ajustar_ancho(self, e=None):
        ancho = getattr(e, "width", None) or self.canvas.winfo_width()
        self.canvas.itemconfigure(self._ventana, width=ancho)

    def _tomar_rueda(self, _e=None):
        for evento in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
            self.bind_all(evento, self._rueda)

    def _rueda(self, e):
        if not self.winfo_exists():
            return
        # Un cuadro de texto con contenido oculto (como el editor largo) se desplaza solo;
        # si se ve completo (la terminal de ejemplo, un bloque de código), se desplaza la página.
        if isinstance(e.widget, (tk.Text, tk.Listbox)):
            try:
                if e.widget.yview() != (0.0, 1.0):
                    return
            except tk.TclError:
                return
        try:
            if not str(e.widget).startswith(str(self)):
                return
        except tk.TclError:
            return
        if self.interior.winfo_height() <= self.canvas.winfo_height():
            return
        paso = -1 if (getattr(e, "num", 0) == 4 or getattr(e, "delta", 0) > 0) else 1
        self.canvas.yview_scroll(paso * 2, "units")

    def arriba(self):
        self.canvas.yview_moveto(0)


class BarraProgreso(tk.Canvas):
    def __init__(self, parent, alto=14, color=None, fondo=None, bg=None, ancho=200):
        color, fondo = color or C["exito"], fondo or C["borde"]
        alto, ancho = px(alto), px(ancho)
        super().__init__(parent, height=alto, width=ancho, bg=bg or parent["bg"],
                         highlightthickness=0, bd=0)
        self.color, self.fondo, self.alto, self.frac = color, fondo, alto, 0
        self.bind("<Configure>", lambda e=None: self._dibujar())

    def poner(self, frac):
        self.frac = max(0.0, min(1.0, frac))
        self._dibujar()

    def _pastilla(self, x1, x2, color):
        r = self.alto / 2
        if x2 - x1 < self.alto:
            x2 = x1 + self.alto
        self.create_oval(x1, 0, x1 + self.alto, self.alto, fill=color, outline="")
        self.create_oval(x2 - self.alto, 0, x2, self.alto, fill=color, outline="")
        self.create_rectangle(x1 + r, 0, x2 - r, self.alto, fill=color, outline="")

    def _dibujar(self):
        self.delete("all")
        w = self.winfo_width()
        if w <= 2:
            w = int(self["width"])
        self._pastilla(0, w - 1, self.fondo)
        if self.frac > 0:
            self._pastilla(0, max(self.alto, (w - 1) * self.frac), self.color)


def bloque_codigo(parent, codigo, fuente=None):
    """Código de solo lectura con colores."""
    lineas = codigo.split("\n")
    t = tk.Text(parent, height=len(lineas), width=max(20, max(len(l) for l in lineas) + 2),
                bg=C["codigo_fondo"], fg=C["codigo_texto"], font=fuente or F["mono"], bd=0,
                padx=px(14), pady=px(10), highlightthickness=0, wrap="none", cursor="arrow")
    t.insert("1.0", codigo)
    resaltar(t)
    t.configure(state="disabled")
    return t


# ── Resaltado de sintaxis ─────────────────────────────────────────────────
_PALABRAS = r"\b(False|None|True|and|as|break|continue|def|elif|else|except|finally|for|from|if|import|in|is|not|or|pass|return|try|while|with|lambda|global)\b"
_FUNCIONES = r"\b(print|input|int|float|str|bool|len|range|type|sum|max|min|sorted|list|dict|abs|round)\b"
_PATRON = re.compile(
    r"(?P<comentario>#[^\n]*)|(?P<texto>[fF]?(\"[^\"\n]*\"?|'[^'\n]*'?))|(?P<clave>" + _PALABRAS +
    r")|(?P<funcion>" + _FUNCIONES + r")|(?P<numero>\b\d+(\.\d+)?\b)")


def resaltar(texto_widget):
    for tag, color in SINTAXIS.items():
        texto_widget.tag_configure(tag, foreground=color)
        texto_widget.tag_remove(tag, "1.0", "end")
    contenido = texto_widget.get("1.0", "end-1c")
    for m in _PATRON.finditer(contenido):
        tag = m.lastgroup
        texto_widget.tag_add(tag, f"1.0+{m.start()}c", f"1.0+{m.end()}c")
    texto_widget.tag_configure("hueco", background="#3F3A8C", foreground="#FFE27A")
    for m in re.finditer(r"___", contenido):
        texto_widget.tag_add("hueco", f"1.0+{m.start()}c", f"1.0+{m.end()}c")


_SINTAXIS_AMIGABLE = [
    ("expected ':'", "Falta «:» al final de la línea."),
    ("was never closed", "Hay un «{}» que no se cierra."),
    ("unmatched", "Sobra un «{}» que no se abrió."),
    ("does not match opening parenthesis", "Los paréntesis o corchetes no coinciden."),
    ("unterminated triple-quoted", "Faltan las triples comillas de cierre."),
    ("unterminated string", "Faltan las comillas de cierre."),
    ("expected an indented block", "La línea de arriba termina en «:», así que esta necesita sangría (4 espacios)."),
    ("unexpected indent", "Esta línea tiene sangría de más."),
    ("unindent does not match", "La sangría no coincide con la de las líneas de arriba."),
    ("Maybe you meant '=='", "Para comparar se usa ==, no =."),
    ("Missing parentheses in call to 'print'", "print necesita paréntesis: print(...)."),
    ("invalid decimal literal", "Un nombre no puede empezar con un número."),
    ("forgot a comma", "¿Falta una coma?"),
    ("cannot assign to", "No se puede guardar un valor ahí: revisa lo que está a la izquierda del =."),
    ("inconsistent use of tabs", "Mezclaste tabulaciones y espacios."),
]


def error_sintaxis(codigo):
    """(línea, mensaje) del primer error de sintaxis, o None. No ejecuta nada."""
    import warnings
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            compile(codigo, "<editor>", "exec")
    except SyntaxError as e:
        texto = e.msg or ""
        linea = e.lineno or 1
        if "expected an indented block" in texto:
            linea = (e.lineno or 2)   # la línea que debía tener sangría
        mensaje = "Python no entiende esta línea."
        for clave, amigable in _SINTAXIS_AMIGABLE:
            if clave in texto:
                simbolo = next((c for c in "([{)]}" if f"'{c}'" in texto), "(")
                mensaje = amigable.format(simbolo)
                break
        lineas = codigo.split("\n")
        if 0 < linea <= len(lineas) and not lineas[linea - 1].strip():
            return None   # línea en blanco: probablemente la está empezando a escribir
        return linea, mensaje
    except (ValueError, RecursionError, MemoryError):
        return None
    return None


class EditorCodigo(tk.Frame):
    """Editor con números de línea, colores, sangría automática y Tab = 4 espacios."""

    def __init__(self, parent, codigo="", alto=9):
        super().__init__(parent, bg=C["codigo_fondo"])
        self.nums = tk.Text(self, width=3, height=1, bg=C["editor_nums_fondo"], fg=C["editor_nums"], font=F["mono"], bd=0,
                            padx=px(6), pady=px(10), highlightthickness=0, state="disabled", cursor="arrow",
                            takefocus=0)
        self.texto = tk.Text(self, height=alto, bg=C["codigo_fondo"], fg=C["codigo_texto"],
                             insertbackground="#FFFFFF", font=F["mono"], bd=0, padx=px(10), pady=px(10),
                             highlightthickness=0, wrap="none", undo=True, tabs=("4c",),
                             selectbackground=C["editor_sel"])
        self.barra = tk.Scrollbar(self, command=self._desplazar)
        self.barra_h = tk.Scrollbar(self, orient="horizontal", command=self.texto.xview)
        self.texto.configure(yscrollcommand=self._al_desplazar, xscrollcommand=self.barra_h.set)
        self.barra_h.pack(side="bottom", fill="x")  # para líneas de código largas
        self.nums.pack(side="left", fill="y")
        self.barra.pack(side="right", fill="y")
        self.aviso = tk.Label(self, text="", font=F["peque_negrita"], bg="#4A1F2A", fg="#FFD7DA",
                              anchor="w", justify="left", padx=px(10), pady=px(4))
        self.texto.pack(side="left", fill="both", expand=True)
        self.texto.tag_configure("error_linea", background="#5A2230")
        self.texto.insert("1.0", codigo)
        self._pendiente = None
        self._revision = None
        self._ultimo_cambio = time.monotonic()
        self.texto.bind("<KeyRelease>", self._programar)
        self.texto.bind("<Tab>", self._tab)
        self.texto.bind("<Shift-Tab>", self._destab)
        self.texto.bind("<ISO_Left_Tab>", self._destab)
        self.texto.bind("<Return>", self._enter)
        self.texto.bind("<BackSpace>", self._borrar)
        self._actualizar()

    def _desplazar(self, *args):
        self.texto.yview(*args)
        self.nums.yview(*args)

    def _al_desplazar(self, a, b):
        self.barra.set(a, b)
        self.nums.yview_moveto(a)

    def _programar(self, _e=None):
        if self._pendiente:
            self.after_cancel(self._pendiente)
        self._pendiente = self.after(150, self._actualizar)
        self._ultimo_cambio = time.monotonic()
        if self._revision:
            self.after_cancel(self._revision)
        self._revision = self.after(900, self._revisar)

    def _revisar(self):
        """Marca un error de sintaxis sin ejecutar el código (solo compila).
        Si el error está en la línea que se está escribiendo, espera un poco más."""
        self._revision = None
        if not self.winfo_exists():
            return
        error = error_sintaxis(self.obtener())
        self.texto.tag_remove("error_linea", "1.0", "end")
        if error is None:
            self.aviso.pack_forget()
            return
        linea, mensaje = error
        cursor = int(self.texto.index("insert").split(".")[0])
        quieto = time.monotonic() - self._ultimo_cambio
        if linea == cursor and quieto < 2.5:
            self._revision = self.after(int((2.6 - quieto) * 1000), self._revisar)
            return
        self.texto.tag_add("error_linea", f"{linea}.0", f"{linea}.end+1c")
        self.aviso.configure(text=f"Línea {linea}: {mensaje}")
        if not self.aviso.winfo_ismapped():
            self.aviso.pack(side="bottom", fill="x", before=self.barra_h)

    def _actualizar(self):
        self._pendiente = None
        resaltar(self.texto)
        n = int(self.texto.index("end-1c").split(".")[0])
        self.nums.configure(state="normal")
        self.nums.delete("1.0", "end")
        self.nums.insert("1.0", "\n".join(str(i) for i in range(1, n + 1)))
        self.nums.configure(state="disabled")
        self.nums.yview_moveto(self.texto.yview()[0])

    def _tab(self, _e):
        self.texto.insert("insert", "    ")
        return "break"

    def _destab(self, _e):
        inicio = self.texto.index("insert linestart")
        linea = self.texto.get(inicio, f"{inicio} lineend")
        quitar = len(linea) - len(linea.lstrip(" "))
        if quitar:
            self.texto.delete(inicio, f"{inicio}+{min(4, quitar)}c")
        return "break"

    def _enter(self, _e):
        linea = self.texto.get("insert linestart", "insert")
        sangria = len(linea) - len(linea.lstrip(" "))
        if linea.rstrip().endswith(":"):
            sangria += 4
        self.texto.insert("insert", "\n" + " " * sangria)
        self.texto.see("insert")
        self._programar()
        return "break"

    def _borrar(self, _e):
        if self.texto.tag_ranges("sel"):
            return None
        antes = self.texto.get("insert linestart", "insert")
        if antes and not antes.strip(" ") and len(antes) % 4 == 0:
            self.texto.delete("insert-4c", "insert")
            return "break"
        return None

    def obtener(self):
        return self.texto.get("1.0", "end-1c")

    def poner(self, codigo):
        self.texto.delete("1.0", "end")
        self.texto.insert("1.0", codigo)
        self._actualizar()
        self.texto.tag_remove("error_linea", "1.0", "end")
        self.aviso.pack_forget()

    def enfocar(self):
        self.texto.focus_set()
        self.texto.mark_set("insert", "end-1c")


class Consola(tk.Text):
    """Salida del programa. Crece con el contenido (hasta un máximo) para que
    no se corten tablas como las de pandas."""
    MAXIMO = 14

    def __init__(self, parent, alto=5):
        self.alto_min = alto
        super().__init__(parent, height=alto, bg=C["consola_fondo"], fg=C["consola_texto"], font=F["mono_peque"],
                         bd=0, padx=px(12), pady=px(8), highlightthickness=0, wrap="word", state="disabled")
        self.tag_configure("error", foreground="#FF8A8F")
        self.tag_configure("info", foreground="#8A90B5")
        self.tag_configure("ok", foreground="#7EE2A8")

    def mostrar(self, partes):
        """partes: lista de (texto, tag o None)."""
        self.configure(state="normal")
        self.delete("1.0", "end")
        for texto, tag in partes:
            self.insert("end", texto, tag or ())
        while self.get("end-2c") == "\n":  # sin línea vacía final
            self.delete("end-2c")
        lineas = int(self.index("end-1c").split(".")[0])
        self.configure(state="disabled", height=max(self.alto_min, min(self.MAXIMO, lineas)))
        self.see("end")


def dibujar_medalla(canvas, cx, cy, r, color, simbolo, apagada=False):
    """Medalla vectorial (barata de dibujar) para los logros. Coordenadas en
    píxeles del diseño base: se escalan aquí."""
    cx, cy, r = px(cx), px(cy), px(r)
    if apagada:
        color = C["bloqueado"]
    canvas.create_polygon(cx - r * .55, cy + r * .5, cx - r * .15, cy + r * .6, cx - r * .45, cy + r * 1.35,
                          cx - r * .7, cy + r * 1.1, fill=mezclar(color, "#000000", .25), outline="")
    canvas.create_polygon(cx + r * .55, cy + r * .5, cx + r * .15, cy + r * .6, cx + r * .45, cy + r * 1.35,
                          cx + r * .7, cy + r * 1.1, fill=mezclar(color, "#000000", .25), outline="")
    canvas.create_oval(cx - r, cy - r, cx + r, cy + r, fill=mezclar(color, "#FFFFFF", .35), outline="")
    canvas.create_oval(cx - r * .8, cy - r * .8, cx + r * .8, cy + r * .8, fill=color, outline="")
    if simbolo in _ICONOS_MEDALLA:
        _ICONOS_MEDALLA[simbolo](canvas, cx, cy, r * 0.5, color)
        return
    tam = max(8, int(r * (0.75 if len(simbolo) <= 1 else 0.5 if len(simbolo) == 2 else 0.42)))
    canvas.create_text(cx, cy, text=simbolo, fill="#FFFFFF", font=(F["_familia"], tam, "bold"))


# Íconos dibujados dentro de las medallas (en vez de una letra). `s` es la mitad del
# tamaño del ícono; las coordenadas van de -1 a 1 alrededor del centro.
def _puntos(cx, cy, s, pares):
    return [v for x, y in pares for v in (cx + x * s, cy + y * s)]


def _icono_llama(cv, cx, cy, s, color):
    # Punta inclinada y una lengua de fuego a la izquierda: así no parece una gota.
    cv.create_polygon(_puntos(cx, cy, s, [(.12, -1.1), (.2, -.75), (.55, -.4), (.72, .05), (.66, .5), (.38, .86),
                                          (0, .96), (-.4, .86), (-.68, .5), (-.72, .02), (-.55, -.45), (-.45, -.1),
                                          (-.25, -.3), (-.12, -.7)]),
                      smooth=True, fill="#FFFFFF", outline="")
    cv.create_polygon(_puntos(cx, cy, s, [(.05, -.12), (.3, .25), (.32, .6), (0, .82), (-.32, .6), (-.22, .3),
                                          (-.08, .2)]),
                      smooth=True, fill=color, outline="")


def _icono_libro(cv, cx, cy, s, color):
    for lado in (-1, 1):
        cv.create_polygon(_puntos(cx, cy, s, [(.06 * lado, -.5), (.95 * lado, -.68), (.95 * lado, .55),
                                              (.06 * lado, .72)]), fill="#FFFFFF", outline="")
        for y in (-.28, 0, .28):      # renglones
            cv.create_line(_puntos(cx, cy, s, [(.24 * lado, y - .02), (.76 * lado, y - .1)]),
                           fill=color, width=max(1, int(s * .1)))


def _icono_foco(cv, cx, cy, s, color):
    cv.create_oval(cx - .62 * s, cy - 1.0 * s, cx + .62 * s, cy + .24 * s, fill="#FFFFFF", outline="")
    cv.create_polygon(_puntos(cx, cy, s, [(-.36, .05), (.36, .05), (.27, .5), (-.27, .5)]), fill="#FFFFFF", outline="")
    cv.create_line(_puntos(cx, cy, s, [(-.2, -.25), (-.08, -.48), (.08, -.25), (.2, -.48)]),
                   fill=color, width=max(1, int(s * .12)))
    for y in (.6, .76):           # rosca
        cv.create_rectangle(cx - .26 * s, cy + y * s, cx + .26 * s, cy + (y + .1) * s, fill="#FFFFFF", outline="")


_ICONOS_MEDALLA = {"llama": _icono_llama, "libro": _icono_libro, "foco": _icono_foco}


# Animaciones de avatar (se compran en la tienda). Cada una es una lista de cuadros:
# (desplazamiento vertical en píxeles del personaje, escala, espejo, destellos).
ANIMAR = [True]            # el modo ligero lo apaga (app.aplicar_ajustes)
_TIC_MS = 110
ANIMACIONES = {
    "saltito": [(0, 1, False, 0)] * 6 + [(-1, 1, False, 0), (-2, 1, False, 0), (-2.5, 1, False, 0),
                                         (-2, 1, False, 0), (-1, 1, False, 0)],
    "flotar": [(round(-1.5 + 1.5 * __import__("math").cos(k / 16 * 6.2832), 2), 1, False, 0) for k in range(16)],
    "latido": [(0, 1, False, 0)] * 6 + [(0, 1.06, False, 0), (0, 1.12, False, 0), (0, 1.06, False, 0),
                                        (0, 1, False, 0), (0, 1.06, False, 0), (0, 1, False, 0)],
    "destello": [(0, 1, False, k) for k in range(12)],
    "arcoiris": [(0, 1, False, 0)] * 12,
}
_DESTELLOS = [(0.12, 0.22), (0.86, 0.3), (0.2, 0.82), (0.8, 0.8), (0.5, 0.06), (0.06, 0.55)]


def avatar_perfil(parent, perfil, tam=44, bg=None, **cambios):
    """El avatar de un perfil con lo que tenga puesto de la tienda (personaje, marco, animación)."""
    from .. import tienda
    datos = {"marco": tienda.marco(perfil), "personaje": tienda.personaje(perfil), "color": perfil["color"],
             "animacion": tienda.animacion(perfil)}
    datos.update(cambios)
    return avatar(parent, perfil["nombre"], datos["color"], tam, bg=bg, marco=datos["marco"],
                  personaje=datos["personaje"], animacion=datos["animacion"])


def avatar(parent, nombre, color, tam=44, bg=None, marco=None, personaje=None, animacion=None):
    """Círculo con la inicial (o con un personaje pixel art). `marco`: un color o "arcoiris".
    `animacion`: una de ANIMACIONES (se mueve solo si el modo ligero está apagado)."""
    bg = bg or C["tarjeta"]
    tam = px(tam)
    cv = tk.Canvas(parent, width=tam, height=tam, bg=bg, highlightthickness=0, bd=0)
    borde = 2
    if marco:
        grosor = max(3, tam // 12)
        if marco == "arcoiris":
            from ..tienda import ARCOIRIS
            for k, c in enumerate(ARCOIRIS):
                cv.create_arc(1, 1, tam - 1, tam - 1, start=k * 60, extent=60, style="arc", outline=c,
                              width=grosor)
        else:
            cv.create_oval(1 + grosor / 2, 1 + grosor / 2, tam - 1 - grosor / 2, tam - 1 - grosor / 2,
                           outline=marco, width=grosor)
        borde = grosor + 2

    from ..tienda import ARCOIRIS

    def cuadro(n):
        """Dibuja el contenido del avatar en el cuadro n de la animación."""
        cv.delete("contenido")
        dy, escala, espejo, destello = (0, 1, False, 0)
        cuadros = ANIMACIONES.get(animacion) if animacion else None
        if cuadros:
            dy, escala, espejo, destello = cuadros[n % len(cuadros)]
        tono = ARCOIRIS[(n // 2) % len(ARCOIRIS)] if animacion == "arcoiris" else color
        if personaje:
            from ..personajes import dibujar
            cv.create_oval(borde, borde, tam - borde, tam - borde, fill=mezclar(tono, "#FFFFFF", .72),
                           outline="", tags="contenido")
            lado = (tam - 2 * borde) * 0.78 * escala
            paso = lado / 16
            dibujar(cv, personaje, (tam - lado) / 2, (tam - lado) / 2 + lado * 0.02 + dy * paso, lado, tono,
                    etiqueta="contenido", espejo=espejo)
        else:
            cv.create_oval(borde, borde, tam - borde, tam - borde, fill=tono, outline="", tags="contenido")
            cv.create_text(tam / 2, tam / 2 + dy * tam / 40, text=(nombre[:1] or "?").upper(), fill="#FFFFFF",
                           font=(F["_familia"], max(6, int(tam * 0.42 * escala)), "bold"), tags="contenido")
        if animacion == "destello":
            for k in range(2):   # dos destellos que van cambiando de lugar
                fx, fy = _DESTELLOS[(destello // 3 + k * 3) % len(_DESTELLOS)]
                x, y = fx * tam, fy * tam
                r = tam / 16 * (1 + (destello % 3 == 1))
                cv.create_polygon(x, y - r * 2, x + r * .5, y - r * .5, x + r * 2, y, x + r * .5, y + r * .5,
                                  x, y + r * 2, x - r * .5, y + r * .5, x - r * 2, y, x - r * .5, y - r * .5,
                                  fill="#FFE27A" if k else "#FFFFFF", outline="", tags="contenido")

    cuadro(0)
    if animacion in ANIMACIONES and ANIMAR[0]:
        cuadros = ANIMACIONES[animacion]
        estado = {"n": 0}

        def tic():
            if not cv.winfo_exists():
                return
            estado["n"] += 1
            n = estado["n"]
            # Solo se redibuja si el cuadro cambia (ahorra trabajo en computadoras lentas).
            if animacion == "arcoiris" or cuadros[n % len(cuadros)] != cuadros[(n - 1) % len(cuadros)]:
                cuadro(n)
            cv.after(_TIC_MS, tic)

        cv.after(_TIC_MS, tic)
    return cv


def etiqueta(parent, texto, fuente="normal", fg=None, bg=None, **kw):
    if "wraplength" in kw:
        kw["wraplength"] = px(kw["wraplength"])
    return tk.Label(parent, text=texto, font=F[fuente], fg=fg or C["texto"],
                    bg=bg or parent["bg"], **kw)
