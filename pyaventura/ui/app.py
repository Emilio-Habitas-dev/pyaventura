"""Ventana principal: cambia entre pantallas destruyendo la anterior, así la
memoria se mantiene baja incluso en equipos modestos."""
import os
import random
import subprocess
import sys
import tkinter as tk

from .. import progreso, sonido
from ..config import APP_NOMBRE, ASSETS, C, aplicar_paleta
from .widgets import F, configurar_escala, crear_fuentes, px


def abrir_archivo(ruta):
    ruta = str(ruta)
    try:
        if sys.platform.startswith("win"):
            os.startfile(ruta)  # noqa: S606
        elif sys.platform == "darwin":
            subprocess.Popen(["open", ruta])
        else:
            subprocess.Popen(["xdg-open", ruta], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return True
    except OSError:
        return False


def carpeta_inicio():
    """Carpeta donde empiezan los diálogos de «Guardar» (Documentos si existe)."""
    from pathlib import Path
    return next((d for d in (Path.home() / "Documentos", Path.home() / "Documents", Path.home() / "Descargas",
                             Path.home() / "Downloads") if d.is_dir()), Path.home())


def exportar_perfil(parent, perfil):
    """Guarda el progreso de `perfil` en un archivo para llevarlo a otra computadora."""
    from tkinter import filedialog, messagebox
    destino = filedialog.asksaveasfilename(
        parent=parent, title="Exportar tu progreso", initialdir=str(carpeta_inicio()),
        initialfile=f"PyAventura_{perfil['nombre']}.pyaventura", defaultextension=".pyaventura",
        filetypes=[("Progreso de PyAventura", "*.pyaventura")])
    if not destino:
        return
    try:
        progreso.exportar(perfil, destino)
    except OSError as e:
        messagebox.showerror(APP_NOMBRE, f"No se pudo exportar:\n{e}", parent=parent)
        return
    messagebox.showinfo(APP_NOMBRE, f"Progreso guardado en:\n{destino}\n\n"
                        "En la otra computadora ábrelo con «Importar».", parent=parent)


def importar_perfil(app, parent):
    """Elige un archivo exportado y lo trae a esta computadora. Si es el perfil que está
    abierto (o uno que ya existe), pregunta antes de reemplazarlo. Devuelve el perfil o None."""
    from tkinter import filedialog, messagebox
    origen = filedialog.askopenfilename(parent=parent, title="Importar un progreso",
                                        initialdir=str(carpeta_inicio()),
                                        filetypes=[("Progreso de PyAventura", "*.pyaventura"), ("Todos", "*")])
    if not origen:
        return None
    try:
        nuevo, _ = progreso.leer_exportado(origen)
    except ValueError:
        messagebox.showerror(APP_NOMBRE, "Ese archivo no es un progreso de PyAventura.", parent=parent)
        return None
    if progreso.existe(nuevo["id"]) and not messagebox.askyesno(
            APP_NOMBRE, f"El perfil «{nuevo['nombre']}» ya está en esta computadora.\n"
            "¿Reemplazarlo por el progreso del archivo?\n\n"
            f"El de esta computadora queda en «Perfiles borrados» durante {progreso.DIAS_PAPELERA} días.",
            parent=parent):
        return None
    try:
        perfil = progreso.importar(origen)
    except (OSError, ValueError) as e:
        messagebox.showerror(APP_NOMBRE, f"No se pudo importar:\n{e}", parent=parent)
        return None
    if app.perfil and app.perfil["id"] == perfil["id"]:
        app.perfil = None   # el abierto fue reemplazado: no se vuelve a guardar encima
    return perfil


def guardar_copia(parent, archivo):
    """Pregunta dónde guardar una copia del diploma (PDF). Devuelve la ruta elegida o None."""
    import shutil
    from pathlib import Path
    from tkinter import filedialog, messagebox
    destino = filedialog.asksaveasfilename(parent=parent, title="¿Dónde guardas tu diploma?",
                                           initialdir=str(carpeta_inicio()), initialfile=Path(archivo).name,
                                           defaultextension=".pdf", filetypes=[("Diploma en PDF", "*.pdf")])
    if not destino:
        return None
    try:
        shutil.copy2(archivo, destino)
    except OSError as e:
        messagebox.showerror(APP_NOMBRE, f"No se pudo guardar el diploma:\n{e}", parent=parent)
        return None
    return destino


class App(tk.Tk):
    def __init__(self):
        super().__init__(className=APP_NOMBRE)   # así el sistema reconoce la ventana como «PyAventura»
        self.title(f"{APP_NOMBRE} · Aprende Python jugando")
        try:   # la Serpiente Py en pixel art (herramientas/generar_icono.py)
            self._icono = tk.PhotoImage(file=str(ASSETS / "icono.png"))
            self.iconphoto(True, self._icono)
        except tk.TclError:
            pass
        self.configure(bg=C["fondo"])
        configurar_escala(self)
        # Tamaño al «restaurar» la ventana; al iniciar se abre maximizada.
        ancho_p, alto_p = self.winfo_screenwidth(), self.winfo_screenheight()
        w, h = min(px(1120), ancho_p - 40), min(px(760), alto_p - 80)
        self.geometry(f"{w}x{h}+{max(0, (ancho_p - w) // 2)}+{max(0, (alto_p - h) // 2 - 20)}")
        self.minsize(min(px(760), w), min(px(540), h))
        crear_fuentes(self)
        # En Linux/Wayland maximizar solo funciona con la ventana ya visible.
        self.bind("<Map>", self._primera_vez_visible)
        self.bind("<F11>", lambda e=None: self.pantalla_completa(not self.attributes("-fullscreen")))
        self.bind("<Escape>", lambda e=None: self.pantalla_completa(False))
        self.perfil = None
        self.pantalla = None
        self.cambiando = False          # ver mostrar()
        self.celebracion = None         # «¡Subiste de nivel!» (ui/celebracion.py)
        self._cerrar_pendiente = False
        self.bind("<Return>", self._enter)
        self.bind("<KP_Enter>", self._enter)
        self.protocol("WM_DELETE_WINDOW", self._cerrar)
        self.ir_perfiles()
        self.after(500, self._revisar_regalo)

    def _revisar_regalo(self):
        """Si el perfil subió de nivel, celebra con confeti y deja reclamar las gemas."""
        if self.perfil and not self.cambiando:
            if self.perfil.get("regalo_pendiente"):   # versiones anteriores: ya estaban sumadas
                self._aviso_gemas(self.perfil.pop("regalo_pendiente"))
                self.guardar()
            elif self.perfil.get("subida_nivel") and self.celebracion is None:
                from .celebracion import Celebracion
                self.celebracion = Celebracion(self)
        self.after(500, self._revisar_regalo)

    def _aviso_gemas(self, cantidad):
        from .iconos import gema
        aviso = tk.Label(self, text=f"  +{cantidad} gemas", image=gema(px(34)), compound="left",
                         font=F["titulo"], fg="#FFFFFF", bg="#1E95D2", padx=px(22), pady=px(10))
        aviso.place(relx=0.5, rely=0.14, anchor="n")
        aviso.lift()
        self._aviso = aviso
        sonido.reproducir("logro")
        self.after(2000, aviso.destroy)

    # ── ventana ──────────────────────────────────────────────────────────
    def maximizar(self):
        """Ocupa toda la pantalla (sin tapar la barra de tareas)."""
        for intento in (lambda: self.state("zoomed"),               # Windows y macOS
                        lambda: self.attributes("-zoomed", True)):  # Linux
            try:
                intento()
                return
            except tk.TclError:
                continue

    def _primera_vez_visible(self, evento):
        if evento.widget is self:
            self.unbind("<Map>")
            self.after(30, self.maximizar)

    def pantalla_completa(self, activar):
        """F11: pantalla completa real (sin bordes ni barra de tareas). Esc: salir."""
        self.attributes("-fullscreen", bool(activar))
        if not activar:
            self.maximizar()

    # ── navegación ───────────────────────────────────────────────────────
    def mostrar(self, clase, *args, **kw):
        """Cambia de pantalla sin que se vea a medio dibujar: la nueva se arma debajo de la
        anterior (tapada por ella) y, cuando ya está completa, se quita la anterior."""
        if self.cambiando:     # un clic hecho mientras se cambiaba de pantalla: se ignora
            return
        anterior = self.pantalla
        nueva = clase(self, *args, **kw)
        if self.pantalla is not anterior:   # al armarse, la nueva ya llevó a otra pantalla
            nueva.destroy()
            return
        self.pantalla = nueva
        nueva.place(x=0, y=0, relwidth=1, relheight=1)
        if anterior is not None:
            nueva.lower(anterior)
            # Mientras se procesa lo pendiente, otros clics no cambian de pantalla y cerrar
            # la ventana se deja para el final (antes, cerrar justo aquí daba un error).
            self.cambiando = True
            try:
                self.update_idletasks()
                self.update()               # tamaños y dibujos de la nueva, todavía tapada
                anterior.destroy()
                self.update()               # se dibuja de una vez lo que la anterior tapaba
            finally:
                self.cambiando = False
            if self._cerrar_pendiente:
                self._cerrar()
                return
        al_mostrar = getattr(nueva, "al_mostrar", None)
        if al_mostrar:
            al_mostrar()
        if self.celebracion is not None and self.celebracion.winfo_exists():
            self.celebracion.encima()   # la celebración queda encima hasta reclamar las gemas
        if getattr(self, "_aviso", None) is not None and self._aviso.winfo_exists():
            self._aviso.lift()   # el aviso de gemas queda encima de la pantalla nueva

    def ir_perfiles(self):
        from .pantallas import PantallaPerfiles
        self.guardar()                     # el perfil abierto queda guardado antes de premiar
        self.perfil = None
        progreso.premiar_semanas()         # premios del ranking de las semanas terminadas
        aplicar_paleta(False)   # la elección de perfil siempre se ve con la paleta clara
        self.configure(bg=C["fondo"])
        self.mostrar(PantallaPerfiles)

    def ir_inicio(self):
        from .pantallas import PantallaInicio
        self.mostrar(PantallaInicio)

    def ir_leccion(self, etapa, leccion, reanudar=None):
        from .leccion import PantallaLeccion
        if self._faltan_librerias(etapa, lambda: self.ir_leccion(etapa, leccion, reanudar), omitible=True):
            return
        self.mostrar(PantallaLeccion, etapa, leccion, reanudar=reanudar)

    def preguntas_salto(self, i_destino):
        """Etapas que se saltarían y sus preguntas: 3 de cada etapa intermedia
        (2 cortas + 1 programa) y el examen completo de la etapa destino."""
        from ..contenido import SECCIONES
        desde = progreso.primera_pendiente(self.perfil, SECCIONES)
        if desde is None or i_destino < desde:
            return [], []
        etapas = SECCIONES[desde:i_destino + 1]
        preguntas = []
        for etapa in etapas[:-1]:
            cortas = [q for q in etapa["examen"] if q["tipo"] != "programa"]
            progs = [q for q in etapa["examen"] if q["tipo"] == "programa"]
            preguntas += random.sample(cortas, min(2, len(cortas))) + random.sample(progs, min(1, len(progs)))
        preguntas += list(etapas[-1]["examen"])
        return etapas, preguntas

    def ir_salto(self, i_destino):
        from .leccion import PantallaLeccion
        etapas, preguntas = self.preguntas_salto(i_destino)
        if not etapas:
            return
        datos_etapa = next((e for e in etapas if e.get("librerias")), None)
        if datos_etapa and self._faltan_librerias(datos_etapa, lambda: self.ir_salto(i_destino)):
            return
        self.mostrar(PantallaLeccion, etapas[-1], None, salto={"etapas": etapas, "preguntas": preguntas})

    def ir_desafio(self):
        from ..contenido import DESAFIOS, SECCIONES
        from .leccion import PantallaLeccion
        reto = progreso.desafio_de_hoy(self.perfil, SECCIONES, DESAFIOS)
        etapa = SECCIONES[reto["etapa"] - 1]
        if self._faltan_librerias(etapa, self.ir_desafio):
            return
        self.mostrar(PantallaLeccion, etapa, None, desafio=reto)

    def ir_relampago(self, etapa, legendario=False):
        from .relampago import PantallaRelampago
        if self._faltan_librerias(etapa, lambda: self.ir_relampago(etapa, legendario), omitible=True):
            return
        self.mostrar(PantallaRelampago, etapa, legendario=legendario)

    def ir_proyecto(self, etapa, reanudar=None):
        from .leccion import PantallaLeccion
        if self._faltan_librerias(etapa, lambda: self.ir_proyecto(etapa, reanudar), omitible=True):
            return
        self.mostrar(PantallaLeccion, etapa, None, proyecto=True, reanudar=reanudar)

    def _faltan_librerias(self, etapa, continuar, omitible=False):
        """Las etapas de NumPy/Pandas piden instalar las librerías la primera vez.
        Si se entra a la sección misma, también se puede omitir."""
        from .. import librerias
        if not etapa.get("librerias") or librerias.disponibles():
            return False
        from .extras import PantallaLibrerias
        self.mostrar(PantallaLibrerias, continuar, etapa if omitible else None)
        return True

    def ir(self, nombre):
        from . import dibujo, extras, social
        for modulo in (extras, dibujo, social):
            if hasattr(modulo, nombre):
                self.mostrar(getattr(modulo, nombre))
                return

    # ── perfil ───────────────────────────────────────────────────────────
    def usar_perfil(self, perfil):
        self.perfil = perfil
        self.aplicar_ajustes()
        from ..contenido import SECCIONES
        progreso.completar_saltos_pendientes(perfil, SECCIONES)
        self._entregar_diplomas_pendientes()
        self.guardar()
        self.ir_inicio()
        self._continuar_leccion()

    def _continuar_leccion(self):
        """Si el perfil dejó una lección o un proyecto a medias, se abre en esa pregunta."""
        from ..contenido import SECCIONES
        e = self.perfil.get("leccion_en_curso")
        if not e or not (e.get("manual") or self.perfil["ajustes"].get("guardar_leccion", True)):
            return
        etapa = next((s for s in SECCIONES if s["id"] == e["seccion"]), None)
        leccion = next((l for l in etapa["lecciones"] if l["id"] == e["leccion"]), None) if etapa else None
        if etapa and e["proyecto"]:
            self.ir_proyecto(etapa, reanudar=e)
        elif leccion:
            self.ir_leccion(etapa, leccion, reanudar=e)
        else:   # el contenido cambió en otra versión: ya no se puede continuar
            self.perfil["leccion_en_curso"] = None
            self.guardar()

    def _entregar_diplomas_pendientes(self):
        """Si una etapa ya está completa pero su diploma no existe (p. ej. proyectos
        aprobados con una versión anterior de la app), se entrega ahora."""
        from .. import certificado
        from ..contenido import ETAPAS, secciones_de
        for gran in ETAPAS:
            secs = secciones_de(gran)
            if gran["id"] not in self.perfil["diplomas"] and progreso.etapa_completa(self.perfil, secs):
                self.perfil["diplomas"][gran["id"]] = certificado.generar(
                    self.perfil, gran, progreso.nota_etapa(self.perfil, secs))

    def aplicar_ajustes(self):
        grande = bool(self.perfil and self.perfil["ajustes"].get("letra_grande"))
        sonido.activo = not self.perfil or self.perfil["ajustes"].get("sonido", True)
        crear_fuentes(self, 1.18 if grande else 1.0)
        from .widgets import ANIMAR, ATAJOS
        ANIMAR[0] = not self.ligero          # modo ligero: avatares quietos
        ATAJOS[0] = not self.perfil or self.perfil["ajustes"].get("atajos", True)
        if self.perfil:
            from ..tienda import tema_editor
            aplicar_paleta(self.perfil["ajustes"].get("oscuro", False), tema_editor(self.perfil))
            self.configure(bg=C["fondo"])

    @property
    def ligero(self):
        return bool(self.perfil and self.perfil["ajustes"].get("ligero"))

    def guardar(self):
        if self.perfil:
            progreso.guardar(self.perfil)

    # ── eventos ──────────────────────────────────────────────────────────
    def _enter(self, evento):
        if self.celebracion is not None and self.celebracion.winfo_exists():
            self.celebracion.reclamar()   # Enter reclama las gemas
            return
        if isinstance(evento.widget, tk.Text):
            return
        manejador = getattr(self.pantalla, "al_enter", None)
        if manejador:
            manejador()

    def _cerrar(self):
        if self.cambiando:     # se está cambiando de pantalla: se cierra apenas termine
            self._cerrar_pendiente = True
            return
        al_salir = getattr(self.pantalla, "al_salir", None)
        if al_salir:
            al_salir()
        self.guardar()
        self.destroy()
