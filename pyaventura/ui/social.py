"""Tienda de recompensas y ranking entre los perfiles de la computadora."""
import tkinter as tk

from .. import progreso, sonido, tienda
from ..config import C, SINTAXIS_BASE, TEMAS_EDITOR
from .extras import _Base
from .iconos import gema, gema_animada
from .widgets import F, Boton, Tarjeta, avatar_perfil, boton_suave, etiqueta, px


# ── Ranking ───────────────────────────────────────────────────────────────
class TablaRanking(tk.Frame):
    """Pestañas (semana / XP total / racha) y la lista ordenada de perfiles."""
    MODOS = [("semana", "Esta semana"), ("xp", "XP total"), ("racha", "Mejor racha")]
    MEDALLAS = {1: "#F2B705", 2: "#9AA6B8", 3: "#CD7F32"}

    def __init__(self, parent, perfiles, yo=None, compacto=False, bg=None):
        self.bg = bg or C["fondo"]
        super().__init__(parent, bg=self.bg)
        self.perfiles, self.yo, self.compacto = perfiles, yo, compacto
        self.modo = "semana"
        self._dibujar()

    def _valor(self, p):
        if self.modo == "semana":
            return progreso.xp_de_la_semana(p), "XP"
        if self.modo == "xp":
            return p["xp"], "XP"
        return p["racha"]["maxima"], "días"

    def _cambiar(self, modo):
        self.modo = modo
        self._dibujar()

    def _dibujar(self):
        for w in self.winfo_children():
            w.destroy()
        pestañas = tk.Frame(self, bg=self.bg)
        pestañas.pack(anchor="w", pady=(px(0), px(6)))
        for modo, texto in self.MODOS:
            if modo == self.modo:
                b = Boton(pestañas, texto, None, color=C["primario"], fuente=F["peque_negrita"], padx=px(12), pady=px(5))
            else:
                b = boton_suave(pestañas, texto, lambda m=modo: self._cambiar(m), fuente=F["peque_negrita"],
                                padx=px(12), pady=px(5))
            b.pack(side="left", padx=(px(0), px(6)))
        premios = {"semana": f"Cada lunes: 1.º +{progreso.PREMIOS_XP[0]}, 2.º +{progreso.PREMIOS_XP[1]}, "
                             f"3.º +{progreso.PREMIOS_XP[2]} gemas",
                   "racha": "",
                   "xp": ""}[self.modo]
        if premios:
            from .iconos import gema
            tk.Label(pestañas, text="  " + premios, image=gema(px(15)), compound="left", font=F["peque"],
                     fg=C["suave"], bg=self.bg).pack(side="left", padx=px(8))

        lista = sorted(self.perfiles, key=lambda p: self._valor(p)[0], reverse=True)
        puesto, anterior = 0, None
        for k, p in enumerate(lista):
            valor, unidad = self._valor(p)
            if valor != anterior:
                puesto, anterior = k + 1, valor
            self._fila(p, puesto, valor, unidad)

    def _fila(self, p, puesto, valor, unidad):
        mio = p["id"] == self.yo
        fondo = C["primario_claro"] if mio else (self.bg if self.compacto else C["tarjeta"])
        fila = tk.Frame(self, bg=fondo, highlightthickness=1,
                        highlightbackground=C["primario"] if mio else C["borde"], padx=px(8), pady=px(4 if self.compacto else 8))
        fila.pack(fill="x", pady=px(2))
        pos = tk.Canvas(fila, width=px(34), height=px(34), bg=fondo, highlightthickness=0)
        pos.pack(side="left")
        medalla = self.MEDALLAS.get(puesto) if valor > 0 else None   # con 0 todavía no hay medalla
        if valor <= 0:
            puesto = "–"
        if medalla:
            pos.create_oval(px(3), px(3), px(31), px(31), fill=medalla, outline="")
        pos.create_text(px(17), px(17), text=str(puesto), font=F["negrita"],
                        fill="#FFFFFF" if medalla else C["suave"])
        avatar_perfil(fila, p, 36 if self.compacto else 46, bg=fondo).pack(side="left", padx=px(8))
        info = tk.Frame(fila, bg=fondo)
        info.pack(side="left")
        etiqueta(info, p["nombre"] + ("  (tú)" if mio else ""), "negrita", bg=fondo).pack(anchor="w")
        nivel = progreso.nivel_xp(p["xp"])[0]
        sub = f"Nivel {nivel}" + (f" · {tienda.titulo(p)}" if tienda.titulo(p) else "")
        etiqueta(info, sub, "peque", fg=C["suave"], bg=fondo).pack(anchor="w")
        etiqueta(fila, f"{valor} {unidad}", "subtitulo", fg=C["primario"], bg=fondo).pack(side="right", padx=px(8))


class PantallaRanking(_Base):
    titulo = "Ranking"
    subtitulo = "Perfiles de esta computadora"

    def __init__(self, app):
        super().__init__(app)
        perfiles = progreso.listar()
        if len(perfiles) < 2:
            etiqueta(self.cont, "El ranking compara los perfiles creados en esta computadora. Con un solo "
                     "perfil todavía no hay con quién competir.", "normal", fg=C["suave"],
                     wraplength=px(700), justify="left").pack(anchor="w", pady=(px(0), px(10)))
        TablaRanking(self.cont, perfiles, yo=app.perfil["id"]).pack(fill="x")


# ── Tienda ────────────────────────────────────────────────────────────────
class PantallaTienda(_Base):
    titulo = "Recompensas"
    subtitulo = "1 gema por cada 10 XP"

    def __init__(self, app):
        super().__init__(app)
        self._dibujar()

    def _dibujar(self):
        for w in self.cont.winfo_children():
            w.destroy()
        p = self.app.perfil
        cab = tk.Frame(self.cont, bg=C["fondo"])
        cab.pack(fill="x")
        avatar_perfil(cab, p, 96, bg=C["fondo"]).pack(side="left")
        info = tk.Frame(cab, bg=C["fondo"])
        info.pack(side="left", padx=px(16))
        etiqueta(info, p["nombre"], "titulo").pack(anchor="w")
        if tienda.titulo(p):
            etiqueta(info, tienda.titulo(p), "negrita", fg=C["primario"]).pack(anchor="w")
        saldo = tk.Frame(cab, bg=C["fondo"])
        saldo.pack(side="right")
        gema_animada(saldo, 44, bg=C["fondo"], ligero=self.app.ligero).pack(side="left", padx=(px(0), px(8)))
        n = progreso.gemas(p)
        etiqueta(saldo, f"{n} gema{'s' if n != 1 else ''}", "titulo", fg=C["primario"]).pack(side="left")

        comprados = p["tienda"]["comprados"]
        for categoria, nombre_cat in tienda.CATEGORIAS:
            etiqueta(self.cont, nombre_cat, "subtitulo").pack(anchor="w", pady=(px(18), px(6)))
            rejilla = tk.Frame(self.cont, bg=C["fondo"])
            rejilla.pack(fill="x")
            # La primera tarjeta es lo original (gratis), después lo que se compra.
            articulos = [None] + [a for a in tienda.CATALOGO if a[1] == categoria]
            columnas = 5 if categoria == "personaje" else 4 if categoria == "animacion" else 3
            for col in range(columnas):
                rejilla.columnconfigure(col, weight=1, uniform=categoria)
            for k, art in enumerate(articulos):
                if art is None:
                    tarjeta = self._original(rejilla, categoria)
                elif categoria in ("personaje", "animacion"):
                    tarjeta = self._personaje(rejilla, art)
                else:
                    tarjeta = self._tarjeta(rejilla, art)
                tarjeta.grid(row=k // columnas, column=k % columnas, sticky="nsew", padx=px(5), pady=px(5))

    def _original(self, parent, categoria):
        """Tarjeta de lo que trae el perfil al empezar: siempre se puede volver a usar."""
        p = self.app.perfil
        nombre = tienda.ORIGINALES[categoria]
        en_uso = categoria not in p["tienda"]["equipado"]
        if categoria in ("personaje", "animacion"):
            t = Tarjeta(parent, padding=10)
            avatar_perfil(t, p, 84, **{"animacion": None, categoria: None}).pack()
            etiqueta(t, nombre, "negrita").pack(pady=(px(4), px(2)))
            caja = t
        else:
            t = Tarjeta(parent, padding=12)
            if categoria == "color":
                avatar_perfil(t, p, 48, color=tienda.color_original(p), animacion=None).pack(side="left")
            elif categoria == "marco":
                avatar_perfil(t, p, 48, marco=None, animacion=None).pack(side="left")
            elif categoria == "titulo":
                etiqueta(t, "—", "subtitulo", fg=C["suave"], width=3).pack(side="left")
            else:
                sint = SINTAXIS_BASE
                muestra = tk.Canvas(t, width=px(60), height=px(44), bg=C["tarjeta"], highlightthickness=0)
                muestra.create_rectangle(0, 0, px(60), px(44), fill="#1E1F33", outline="")
                for k, clave in enumerate(("clave", "funcion", "texto")):
                    muestra.create_rectangle(px(8), px(8 + k * 11), px(28 + k * 10), px(13 + k * 11),
                                             fill=sint[clave], outline="")
                muestra.pack(side="left")
            caja = tk.Frame(t, bg=C["tarjeta"])
            caja.pack(side="left", fill="x", expand=True, padx=(px(10), px(0)))
            etiqueta(caja, nombre, "negrita").pack(anchor="w")
        if en_uso:
            etiqueta(caja, "✓ En uso", "peque_negrita", fg=C["exito"]).pack(anchor="w" if caja is not t else None)
        else:
            boton_suave(caja, "Usar", lambda: self._quitar(categoria), fuente=F["peque_negrita"],
                        padx=px(10), pady=px(3)).pack(anchor="w" if caja is not t else None, pady=(px(3), px(0)))
        return t

    def _accion(self, parent, art):
        """Botón según el estado: comprar, usar o «en uso»."""
        id_, categoria, _, precio, _ = art
        p = self.app.perfil
        if p["tienda"]["equipado"].get(categoria) == id_:
            return etiqueta(parent, "✓ En uso", "peque_negrita", fg=C["exito"])
        if id_ in p["tienda"]["comprados"]:
            return boton_suave(parent, "Usar", lambda: self._equipar(id_), fuente=F["peque_negrita"], padx=px(10), pady=px(3))
        if precio:
            b = Boton(parent, f" {precio}", lambda: self._comprar(id_), color=C["primario"], fuente=F["peque_negrita"],
                      padx=px(10), pady=px(3), image=gema(px(15)), compound="left")
        else:
            b = Boton(parent, "Gratis", lambda: self._comprar(id_), color=C["primario"], fuente=F["peque_negrita"],
                      padx=px(10), pady=px(3))
        if progreso.gemas(p) < precio:
            b.activar(False)
        return b

    def _personaje(self, parent, art):
        """Tarjeta grande: personajes y animaciones (la animación se ve con tu personaje)."""
        _, categoria, nombre, _, valor = art
        t = Tarjeta(parent, padding=10)
        quieto = {} if categoria == "animacion" else {"animacion": None}   # solo se mueven las animaciones
        avatar_perfil(t, self.app.perfil, 84, **dict(quieto, **{categoria: valor})).pack()
        etiqueta(t, nombre, "negrita").pack(pady=(px(4), px(2)))
        self._accion(t, art).pack()
        return t

    def _tarjeta(self, parent, art):
        _, categoria, nombre, _, valor = art
        p = self.app.perfil
        t = Tarjeta(parent, padding=12)
        if categoria == "color":
            avatar_perfil(t, p, 48, color=valor, animacion=None).pack(side="left")
        elif categoria == "marco":
            avatar_perfil(t, p, 48, marco=valor, animacion=None).pack(side="left")
        elif categoria == "titulo":
            etiqueta(t, "Aa", "subtitulo", fg=C["primario"], width=3).pack(side="left")
        else:
            tema = TEMAS_EDITOR[valor]
            sint = dict(SINTAXIS_BASE, **tema.get("sintaxis", {}))
            muestra = tk.Canvas(t, width=px(60), height=px(44), bg=C["tarjeta"], highlightthickness=0)
            muestra.create_rectangle(0, 0, px(60), px(44), fill=tema.get("codigo_fondo", "#1E1F33"), outline="")
            for k, clave in enumerate(("clave", "funcion", "texto")):
                muestra.create_rectangle(px(8), px(8 + k * 11), px(28 + k * 10), px(13 + k * 11), fill=sint[clave], outline="")
            muestra.pack(side="left")
        info = tk.Frame(t, bg=C["tarjeta"])
        info.pack(side="left", fill="x", expand=True, padx=(px(10), px(0)))
        etiqueta(info, nombre, "negrita").pack(anchor="w")
        self._accion(info, art).pack(anchor="w", pady=(px(3), px(0)))
        return t

    def _comprar(self, id_):
        if tienda.comprar(self.app.perfil, id_):
            sonido.reproducir("logro")
            self._aplicar()

    def _equipar(self, id_):
        tienda.equipar(self.app.perfil, id_)
        self._aplicar()

    def _quitar(self, categoria):
        tienda.quitar(self.app.perfil, categoria)
        self._aplicar()

    def _aplicar(self):
        self.app.aplicar_ajustes()   # el tema del editor cambia los colores del código
        self.app.guardar()
        y = self.cuerpo.canvas.yview()[0] if hasattr(self.cuerpo, "canvas") else None
        self._dibujar()
        if y is not None:
            self.after(30, lambda: self.cuerpo.canvas.yview_moveto(y))
