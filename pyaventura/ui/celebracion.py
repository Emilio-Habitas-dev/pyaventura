"""Celebración al subir de nivel: confeti, «¡Subiste de nivel!» y el botón para
reclamar las gemas del regalo (que no se suman hasta reclamarlas)."""
import math
import random
import tkinter as tk

from .. import progreso, sonido
from ..config import C
from .widgets import ANIMAR, F, Boton, mezclar, px

COLORES = ["#FF5A5F", "#FFB400", "#00A699", "#3B82F6", "#A855F7", "#22C55E", "#F97316"]


class Celebracion(tk.Canvas):
    """Tapa toda la ventana. Se cierra al reclamar las gemas (botón o Enter)."""

    def __init__(self, app):
        super().__init__(app, bg=mezclar(C["fondo"], "#000000", .6), highlightthickness=0)
        self.app = app
        self.subida = dict(app.perfil["subida_nivel"])
        self._tarea = None
        self.confeti = []
        from .iconos import gema
        self.boton = Boton(self, f"  Reclamar +{self.subida['gemas']} gemas", self.reclamar,
                           color=C["exito"], padx=px(26), pady=px(12), image=gema(px(26)), compound="left")
        self.place(x=0, y=0, relwidth=1, relheight=1)
        self.encima()
        self.bind("<Configure>", self._dibujar)
        sonido.reproducir("celebracion")

    def encima(self):
        """Por encima de la pantalla actual (en un Canvas, lift() mueve dibujos, no el widget)."""
        self.tk.call("raise", self._w)

    def _dibujar(self, _e=None):
        ancho, alto = self.winfo_width(), self.winfo_height()
        if ancho < 50:
            return
        self.delete("tarjeta")
        cx, cy = ancho / 2, alto / 2
        w, h = px(460), px(330)
        self.create_rectangle(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, fill=C["tarjeta"],
                              outline=C["amarillo"], width=px(4), tags="tarjeta")
        self.create_text(cx, cy - px(115), text="¡SUBISTE DE NIVEL!", fill=C["primario"],
                         font=(F["_familia"], px(26), "bold"), tags="tarjeta")
        r = px(58)
        self.create_oval(cx - r, cy - px(70), cx + r, cy - px(70) + 2 * r, fill=C["amarillo"],
                         outline=mezclar(C["amarillo"], "#000000", .2), width=px(4), tags="tarjeta")
        self.create_text(cx, cy - px(70) + r, text=str(self.subida["nivel"]), fill="#FFFFFF",
                         font=(F["_familia"], px(48), "bold"), tags="tarjeta")
        self.create_text(cx, cy + px(70), text=f"Ahora eres nivel {self.subida['nivel']}", fill=C["texto"],
                         font=F["subtitulo"], tags="tarjeta")
        self.create_window(cx, cy + px(122), window=self.boton, tags="tarjeta")
        if not self.confeti:
            self._crear_confeti(ancho, alto)
        self.tag_raise("tarjeta")

    def _crear_confeti(self, ancho, alto):
        for _ in range(110):
            x, y = random.uniform(0, ancho), random.uniform(-alto, alto if not ANIMAR[0] else 0)
            t = px(random.choice((6, 8, 10)))
            forma = self.create_rectangle if random.random() < .6 else self.create_oval
            item = forma(x, y, x + t, y + t * random.choice((1, 1.6)), fill=random.choice(COLORES), outline="")
            self.confeti.append([item, random.uniform(2, 5) * px(1), random.uniform(0, 6.3), random.uniform(.03, .09)])
        if ANIMAR[0]:          # en modo ligero el confeti queda quieto
            self._animar()

    def _animar(self):
        alto = self.winfo_height()
        for p in self.confeti:
            item, vel, fase, giro = p
            p[2] = fase + giro
            self.move(item, math.sin(p[2]) * px(1.5), vel)
            if self.coords(item)[1] > alto:
                self.move(item, 0, -alto - px(20))
        self.tag_raise("tarjeta")
        self._tarea = self.after(33, self._animar)

    def reclamar(self):
        if self._tarea:
            self.after_cancel(self._tarea)
            self._tarea = None
        gemas = progreso.reclamar_subida_nivel(self.app.perfil)
        self.app.guardar()
        self.app.celebracion = None
        self.destroy()
        if gemas:
            self.app._aviso_gemas(gemas)

    def destroy(self):
        if self._tarea:
            self.after_cancel(self._tarea)
            self._tarea = None
        super().destroy()
