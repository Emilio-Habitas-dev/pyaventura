"""Pantalla de perfiles y pantalla de inicio (mapa de etapas y secciones)."""
import tkinter as tk
from tkinter import messagebox

from .. import progreso, sonido, tienda
from ..config import APP_NOMBRE, C, COLORES_AVATAR
from ..contenido import DESAFIOS, ETAPAS, SECCIONES, secciones_de
from ..sprite import SpriteRacha
from .relampago import COLOR_LEGENDARIO, LEGENDARIO_SEGUNDOS
from .widgets import (F, BarraProgreso, Boton, Desplazable, Tarjeta, avatar, avatar_perfil, boton_suave, dibujar_medalla,
                      escalar_canvas, etiqueta, fpt, mezclar, px)


class PantallaPerfiles(tk.Frame):
    def __init__(self, app):
        super().__init__(app, bg=C["fondo"])
        self.app = app
        self.color = COLORES_AVATAR[0]

        cuerpo = Desplazable(self)
        cuerpo.pack(fill="both", expand=True)
        col = tk.Frame(cuerpo.interior, bg=C["fondo"])
        col.pack(pady=px(24), padx=px(16))

        cab = tk.Frame(col, bg=C["fondo"])
        cab.pack()
        SpriteRacha(cab, "activa", 2, ligero=False, bg=C["fondo"]).pack(side="left", padx=(px(0), px(12)))
        textos = tk.Frame(cab, bg=C["fondo"])
        textos.pack(side="left")
        etiqueta(textos, APP_NOMBRE, "enorme", fg=C["primario"]).pack(anchor="w")
        etiqueta(textos, "Aprende Python jugando", "normal",
                 fg=C["suave"]).pack(anchor="w")

        perfiles = progreso.listar()
        if perfiles:
            etiqueta(col, "¿Quién va a programar hoy?", "subtitulo").pack(pady=(px(26), px(8)))
            lista = tk.Frame(col, bg=C["fondo"])
            lista.pack()
            for i, p in enumerate(perfiles):
                self._tarjeta_perfil(lista, p).grid(row=i // 3, column=i % 3, padx=px(6), pady=px(6), sticky="nsew")
            if len(perfiles) >= 2:
                from .social import TablaRanking
                caja_r = Tarjeta(col, padding=16)
                caja_r.pack(fill="x", pady=(px(18), px(0)))
                etiqueta(caja_r, "Ranking", "subtitulo").pack(anchor="w", pady=(px(0), px(6)))
                TablaRanking(caja_r, perfiles, compacto=True, bg=C["tarjeta"]).pack(fill="x")

        nueva = Tarjeta(col, padding=20)
        nueva.pack(pady=(px(26), px(10)), fill="x")
        etiqueta(nueva, "Crear un perfil nuevo", "subtitulo").pack(anchor="w")
        etiqueta(nueva, "Nombre (aparece en los diplomas):", "peque",
                 fg=C["suave"]).pack(anchor="w", pady=(px(4), px(6)))
        fila = tk.Frame(nueva, bg=C["tarjeta"])
        fila.pack(fill="x")
        self.nombre = tk.Entry(fila, font=F["subtitulo"], bd=0, highlightthickness=2,
                               highlightbackground=C["borde"], highlightcolor=C["primario"],
                               bg=C["entrada_fondo"], fg=C["texto"], width=22)
        self.nombre.pack(side="left", ipady=px(6), fill="x", expand=True)
        self.colores = tk.Frame(nueva, bg=C["tarjeta"])
        self.colores.pack(anchor="w", pady=px(10))
        self._dibujar_colores()
        fila_b = tk.Frame(nueva, bg=C["tarjeta"])
        fila_b.pack(fill="x")
        boton_suave(fila_b, "Importar un perfil", self._importar, fuente=F["peque_negrita"]).pack(side="left")
        Boton(fila_b, "Crear y empezar  →", self._crear, color=C["exito"]).pack(side="right")
        if not perfiles:
            self.nombre.focus_set()

        borrados = progreso.listar_borrados()
        if borrados:
            caja = Tarjeta(col, padding=16)
            caja.pack(fill="x", pady=(px(4), px(10)))
            etiqueta(caja, "Perfiles borrados", "subtitulo").pack(anchor="w")
            etiqueta(caja, f"Se pueden recuperar durante {progreso.DIAS_PAPELERA} días.", "peque",
                     fg=C["suave"]).pack(anchor="w", pady=(px(0), px(8)))
            for b in borrados:
                fila_b = tk.Frame(caja, bg=C["tarjeta"])
                fila_b.pack(fill="x", pady=px(3))
                avatar_perfil(fila_b, dict(b, color=b.get("color", COLORES_AVATAR[0])), 34).pack(side="left")
                quedan = progreso.dias_restantes(b)
                nivel = progreso.nivel_xp(b.get("xp", 0))[0]
                etiqueta(fila_b, f"{b['nombre']} · Nivel {nivel} · quedan {quedan} día{'s' if quedan != 1 else ''}",
                         "normal").pack(side="left", padx=px(10))
                boton_suave(fila_b, "Restaurar", lambda b=b: self._restaurar(b), fuente=F["peque_negrita"],
                            padx=px(12), pady=px(5)).pack(side="right")

    def _tarjeta_perfil(self, parent, p):
        t = Tarjeta(parent, padding=12)
        nivel, _, _ = progreso.nivel_xp(p["xp"])
        estado, dias = progreso.estado_racha(p)
        av = avatar_perfil(t, p, 48)
        av.pack(side="left")
        info = tk.Frame(t, bg=C["tarjeta"])
        info.pack(side="left", padx=px(10))
        etiqueta(info, p["nombre"], "negrita").pack(anchor="w")
        etiqueta(info, f"Nivel {nivel} · Racha {dias} día{'s' if dias != 1 else ''}", "peque",
                 fg=C["suave"]).pack(anchor="w")
        borrar = etiqueta(info, "Eliminar", "peque", fg=C["error"], cursor="hand2")
        borrar.pack(anchor="w")
        borrar.bind("<Button-1>", lambda e=None: self._borrar(p))
        for w in (t, av, info) + tuple(info.winfo_children()[:2]):
            w.bind("<Button-1>", lambda e=None: (sonido.reproducir("clic"), self.app.usar_perfil(p)))
            w.configure(cursor="hand2")
        return t

    def _dibujar_colores(self):
        for w in self.colores.winfo_children():
            w.destroy()
        etiqueta(self.colores, "Tu color:", "peque", fg=C["suave"]).pack(side="left", padx=(px(0), px(8)))
        for color in COLORES_AVATAR:
            cv = tk.Canvas(self.colores, width=px(34), height=px(34), bg=C["tarjeta"], highlightthickness=0,
                           cursor="hand2")
            if color == self.color:
                cv.create_oval(1, 1, 33, 33, outline=C["texto"], width=2)
            cv.create_oval(5, 5, 29, 29, fill=color, outline="")
            escalar_canvas(cv)
            cv.pack(side="left", padx=px(2))
            cv.bind("<Button-1>", lambda e, c=color: self._elegir_color(c))

    def _elegir_color(self, color):
        self.color = color
        self._dibujar_colores()

    def _crear(self):
        nombre = self.nombre.get().strip()
        if len(nombre) < 2:
            messagebox.showinfo(APP_NOMBRE, "El nombre necesita al menos 2 letras.", parent=self)
            self.nombre.focus_set()
            return
        self.app.usar_perfil(progreso.crear(nombre, self.color))

    def _importar(self):
        from .app import importar_perfil
        perfil = importar_perfil(self.app, self)
        if perfil:
            self.app.usar_perfil(perfil)

    def _borrar(self, p):
        if messagebox.askyesno(APP_NOMBRE, f"¿Eliminar el perfil de {p['nombre']}?\n"
                               f"Se podrá recuperar durante {progreso.DIAS_PAPELERA} días.", parent=self):
            progreso.borrar(p)
            self.app.ir_perfiles()

    def _restaurar(self, b):
        try:
            progreso.restaurar(b["id"])
        except (OSError, ValueError):
            messagebox.showinfo(APP_NOMBRE, "No se pudo restaurar el perfil.", parent=self)
        self.app.ir_perfiles()

    def al_enter(self):
        if self.nombre.get().strip():
            self._crear()


class PantallaInicio(tk.Frame):
    def __init__(self, app):
        super().__init__(app, bg=C["fondo"])
        self.app = app
        self.p = app.perfil
        self._barra_superior()
        cuerpo = Desplazable(self)
        cuerpo.pack(fill="both", expand=True)
        cont = cuerpo.interior
        self._saludo(cont)
        self._tarjeta_desafio(cont)
        self.after(400, self._premio_pendiente)
        partes = []   # el mapa: cada etapa grande con su encabezado y sus secciones
        for gran in ETAPAS:
            partes.append(lambda g=gran: self._encabezado_etapa(cont, g))
            for seccion in secciones_de(gran):
                partes.append(lambda s=seccion: self._tarjeta_etapa(cont, SECCIONES.index(s), s))
        partes.append(lambda: tk.Frame(cont, bg=C["fondo"], height=20).pack())
        # Lo que se ve al abrir se arma ya; el resto del mapa se agrega de a una sección con
        # la pantalla ya visible (armarlo todo junto dejaba la app sin responder ~1,5 s).
        for armar in partes[:4]:
            armar()
        self._tarea_mapa = None
        self._resto_mapa = partes[4:]

    def al_mostrar(self):
        """La app ya muestra la pantalla: recién ahora se agrega el resto del mapa."""
        self._armar_resto(self._resto_mapa)

    def _armar_resto(self, partes):
        self._tarea_mapa = None
        if partes:
            partes[0]()
            self._tarea_mapa = self.after(10, self._armar_resto, partes[1:])

    def destroy(self):
        if getattr(self, "_tarea_mapa", None):
            self.after_cancel(self._tarea_mapa)
        super().destroy()

    def _encabezado_etapa(self, cont, gran):
        """Encabezado de una etapa grande: progreso hacia su diploma."""
        p = self.p
        secs = secciones_de(gran)
        hechas = len(progreso.secciones_aprobadas(p, secs))
        diploma = p["diplomas"].get(gran["id"])
        caja = tk.Frame(cont, bg=gran["color"], padx=px(20), pady=px(14))
        caja.pack(fill="x", padx=px(24), pady=(px(22), px(4)))
        izq = tk.Frame(caja, bg=gran["color"])
        izq.pack(side="left", fill="x", expand=True)
        etiqueta(izq, f"ETAPA {gran['numero']}", "peque_negrita", fg="#FFFFFF", bg=gran["color"]).pack(anchor="w")
        etiqueta(izq, gran["titulo"], "titulo", fg="#FFFFFF", bg=gran["color"]).pack(anchor="w")
        etiqueta(izq, gran["descripcion"], "peque", fg="#FFFFFF", bg=gran["color"]).pack(anchor="w")
        der = tk.Frame(caja, bg=gran["color"])
        der.pack(side="right", anchor="center")
        if diploma:
            from .app import abrir_archivo
            Boton(der, "★  Ver mi diploma", lambda: abrir_archivo(diploma["archivo"]), color=C["amarillo"],
                  fg=C["texto"]).pack(anchor="e")
        else:
            etiqueta(der, f"Diploma: {hechas} de {len(secs)} secciones", "negrita", fg="#FFFFFF",
                     bg=gran["color"]).pack(anchor="e")
            barra = BarraProgreso(der, alto=10, color=C["amarillo"], fondo=mezclar(gran["color"], "#FFFFFF", .35),
                                  ancho=220, bg=gran["color"])
            barra.pack(anchor="e", pady=(px(4), px(0)))
            barra.poner(hechas / len(secs))

    # ── barra superior ───────────────────────────────────────────────────
    def _barra_superior(self):
        p = self.p
        barra = tk.Frame(self, bg=C["tarjeta"], highlightbackground=C["borde"], highlightthickness=1,
                         padx=px(14), pady=px(8))
        barra.pack(fill="x")
        avatar_perfil(barra, p, 46).pack(side="left")
        info = tk.Frame(barra, bg=C["tarjeta"])
        info.pack(side="left", padx=px(10))
        nivel, xp_nivel, necesaria = progreso.nivel_xp(p["xp"])
        nombre_fila = tk.Frame(info, bg=C["tarjeta"])
        nombre_fila.pack(anchor="w")
        etiqueta(nombre_fila, p["nombre"], "negrita").pack(side="left")
        if tienda.titulo(p):
            etiqueta(nombre_fila, "  " + tienda.titulo(p), "peque_negrita", fg=C["primario"]).pack(side="left")
        etiqueta(info, f"Nivel {nivel} · {xp_nivel}/{necesaria} XP", "peque", fg=C["suave"]).pack(anchor="w")
        bp = BarraProgreso(info, alto=8, color=C["amarillo"], ancho=150)
        bp.pack(anchor="w", pady=(px(2), px(0)))
        bp.poner(xp_nivel / necesaria)

        estado, dias = progreso.estado_racha(p)
        racha = tk.Frame(barra, bg=C["tarjeta"])
        racha.pack(side="right", padx=(px(10), px(0)))
        from .iconos import gema
        n = progreso.gemas(p)
        saldo = tk.Label(barra, text=f" {n}", image=gema(px(26)), compound="left", font=F["titulo"],
                         fg=C["primario"], bg=C["tarjeta"], cursor="hand2", padx=px(6))
        saldo.pack(side="right", padx=(px(10), px(4)))
        saldo.bind("<Button-1>", lambda e=None: self.app.ir("PantallaTienda"))
        SpriteRacha(racha, "activa" if estado == "activa" else "apagada", 1,
                    ligero=self.app.ligero, bg=C["tarjeta"]).pack(side="left")
        txt = tk.Frame(racha, bg=C["tarjeta"])
        txt.pack(side="left")
        etiqueta(txt, str(dias), "titulo", fg=C["naranja"] if estado == "activa" else C["suave"]).pack(anchor="w")
        aviso = {"activa": "hoy ✓", "pendiente": "pendiente hoy",
                 "apagada": "días de racha"}[estado]
        etiqueta(txt, aviso, "peque", fg=C["suave"]).pack(anchor="w")

        botones = tk.Frame(barra, bg=C["tarjeta"])
        botones.pack(side="right")
        for texto, destino in (("Dibujo", "PantallaDibujo"), ("Zona libre", "PantallaZonaLibre"),
                               ("Ranking", "PantallaRanking"), ("Recompensas", "PantallaTienda"), ("Logros", "PantallaLogros"),
                               ("Diplomas", "PantallaCertificados"), ("Ajustes", "PantallaAjustes")):
            extra = {}
            if destino == "PantallaLogros":
                from .. import logros
                from .iconos import gema
                pendiente = logros.total_por_reclamar(self.p)
                if pendiente:   # hay gemas de logros sin reclamar
                    texto = f"Logros +{pendiente}"
                    extra = {"image": gema(px(14)), "compound": "right"}
            boton_suave(botones, texto, lambda d=destino: self.app.ir(d), fuente=F["peque_negrita"],
                        padx=px(10), pady=px(6), **extra).pack(side="left", padx=px(3))

    # ── Premios del ranking semanal: reclamar y felicitar ────────────────
    _LUGAR = {1: "primer", 2: "segundo", 3: "tercer"}
    _MEDALLA = {1: "#F2B705", 2: "#9AA6B8", 3: "#CD7F32"}

    def _premio_pendiente(self):
        """Si el perfil ganó en el ranking de la semana pasada, muestra la tarjeta para reclamar."""
        if not self.winfo_exists():
            return
        pendientes = progreso.premios_pendientes(self.p)
        if pendientes:
            self._tarjeta_premio(pendientes[0])

    def _capa_premio(self):
        capa = tk.Frame(self, bg=mezclar(C["fondo"], "#000000", .35))
        capa.place(relx=0, rely=0, relwidth=1, relheight=1)
        capa.lift()
        tarjeta = Tarjeta(capa, padding=30)
        tarjeta.place(relx=0.5, rely=0.45, anchor="center")
        return capa, tarjeta

    def _medalla(self, parent, puesto, tam=120):
        cv = tk.Canvas(parent, width=px(tam), height=px(tam * 1.25), bg=C["tarjeta"], highlightthickness=0)
        dibujar_medalla(cv, tam / 2, tam / 2, tam * 0.4, self._MEDALLA.get(puesto, C["primario"]), str(puesto))
        return cv

    def _tarjeta_premio(self, premio):
        from .iconos import gema
        capa, t = self._capa_premio()
        etiqueta(t, "RANKING DE LA SEMANA", "peque_negrita", fg=C["primario"]).pack()
        self._medalla(t, premio["puesto"]).pack(pady=(px(8), px(0)))
        etiqueta(t, "¡Tienes un premio esperando!", "titulo").pack()
        etiqueta(t, "Lo ganaste por tu XP de la semana pasada.", "normal", fg=C["suave"]).pack(pady=(px(4), px(16)))
        Boton(t, f"  Reclamar +{premio['gemas']} gemas", lambda: self._reclamar_premio(capa, premio),
              color=C["exito"], padx=px(26), pady=px(10), image=gema(px(24)), compound="left").pack()
        sonido.reproducir("logro")

    def _reclamar_premio(self, capa, premio):
        from .iconos import gema
        progreso.reclamar_premio(self.p, premio)
        self.app.guardar()
        capa.destroy()
        capa, t = self._capa_premio()
        etiqueta(t, "¡FELICIDADES!", "enorme", fg=self._MEDALLA.get(premio["puesto"], C["primario"])).pack()
        lugar = self._LUGAR.get(premio["puesto"], f"{premio['puesto']}.º")
        etiqueta(t, f"Quedaste en {lugar} lugar del ranking", "titulo").pack(pady=(px(4), px(0)))
        etiqueta(t, f"semana {premio['semana'].split('-S')[1]} de {premio['semana'].split('-S')[0]}", "normal",
                 fg=C["suave"]).pack()
        self._medalla(t, premio["puesto"], 150).pack(pady=px(8))
        tk.Label(t, text=f"  +{premio['gemas']} gemas", image=gema(px(34)), compound="left", font=F["titulo"],
                 fg="#1E95D2", bg=C["tarjeta"]).pack(pady=(px(0), px(16)))
        Boton(t, "Continuar  →", lambda: self._cerrar_premio(capa), color=C["primario"], padx=px(30)).pack()
        sonido.reproducir("celebracion")

    def _cerrar_premio(self, capa):
        capa.destroy()
        if progreso.premios_pendientes(self.p):   # si ganó varias semanas, el siguiente premio
            self._premio_pendiente()
        else:
            self.app.ir_inicio()                  # para que el saldo de gemas se vea actualizado

    def _saludo(self, cont):
        estado, dias = progreso.estado_racha(self.p)
        siguiente = self._siguiente_leccion()
        caja = tk.Frame(cont, bg=C["fondo"])
        caja.pack(fill="x", padx=px(24), pady=(px(18), px(4)))
        etiqueta(caja, f"¡Hola, {self.p['nombre'].split()[0]}!", "titulo").pack(anchor="w")
        if estado == "pendiente":
            msg = f"Racha: {dias} día{'s' if dias != 1 else ''}. Falta la práctica de hoy."
        elif estado == "activa":
            msg = "Práctica de hoy hecha."
        else:
            msg = "Lecciones de 3 a 5 minutos."
        etiqueta(caja, msg, "normal", fg=C["suave"], wraplength=720, justify="left").pack(anchor="w")
        if siguiente:
            texto, accion = siguiente
            Boton(caja, f"Continuar: {texto}  →", accion, color=C["exito"]).pack(anchor="w", pady=(px(10), px(0)))

    def _tarjeta_desafio(self, cont):
        """Tarjeta del desafío del día: qué toca hoy, si ya se hizo y los últimos 7 días."""
        from datetime import date, datetime, timedelta
        p = self.p
        reto = progreso.desafio_de_hoy(p, SECCIONES, DESAFIOS)
        hecho = progreso.desafio_completado(p)
        t = Tarjeta(cont, padding=0, borde=C["naranja"])
        t.pack(fill="x", padx=px(24), pady=(px(12), px(4)))
        tk.Frame(t, bg=C["naranja"], width=px(8)).pack(side="left", fill="y")
        dentro = tk.Frame(t, bg=C["tarjeta"], padx=px(18), pady=px(12))
        dentro.pack(side="left", fill="both", expand=True)

        izq = tk.Frame(dentro, bg=C["tarjeta"])
        izq.pack(side="left", fill="both", expand=True)
        etiqueta(izq, f"DESAFÍO DEL DÍA · {progreso.fecha_bonita(date.today()).upper()}", "peque_negrita",
                 fg=C["naranja"]).pack(anchor="w")
        etiqueta(izq, reto["titulo"], "subtitulo").pack(anchor="w")
        etiqueta(izq, "Pon a prueba tus conocimientos", "peque_negrita", fg=C["suave"]).pack(anchor="w")
        if hecho:
            manana = datetime.combine(date.today() + timedelta(days=1), datetime.min.time())
            falta = int((manana - datetime.now()).total_seconds() // 60)
            etiqueta(izq, f"✓ Completado. Próximo en {falta // 60} h {falta % 60} min.", "normal",
                     fg=C["exito"]).pack(anchor="w")
        else:
            etiqueta(izq, f"Sección {reto['etapa']} · +30 XP (+10 sin ayuda)", "normal", fg=C["suave"]).pack(anchor="w")
        # últimos 7 días
        dias = tk.Frame(izq, bg=C["tarjeta"])
        dias.pack(anchor="w", pady=(px(6), px(0)))
        for fecha, ok in progreso.ultimos_dias_desafio(p):
            caja = tk.Frame(dias, bg=C["tarjeta"])
            caja.pack(side="left", padx=(px(0), px(6)))
            cv = tk.Canvas(caja, width=px(22), height=px(22), bg=C["tarjeta"], highlightthickness=0)
            cv.pack()
            es_hoy = fecha == date.today()
            cv.create_oval(2, 2, 20, 20, fill=C["naranja"] if ok else C["borde"],
                           outline=C["texto"] if es_hoy else "", width=2 if es_hoy else 0)
            if ok:
                cv.create_text(11, 11, text="✓", fill="#FFFFFF", font=(F["_familia"], fpt(9), "bold"))
            escalar_canvas(cv)
            etiqueta(caja, progreso.DIAS[fecha.weekday()][:2].capitalize(), "peque", fg=C["suave"]).pack()
        total = p["stats"].get("desafios", 0)
        etiqueta(dias, f"  {total} desafío{'s' if total != 1 else ''} superado{'s' if total != 1 else ''}",
                 "peque_negrita", fg=C["suave"]).pack(side="left", anchor="n", padx=px(6))

        Boton(dentro, "Practicar otra vez" if hecho else "Empezar  →", self.app.ir_desafio,
              color=C["primario_claro"] if hecho else C["naranja"],
              fg=C["primario"] if hecho else "#FFFFFF").pack(side="right", anchor="center")

    def _siguiente_leccion(self):
        """Devuelve (texto, acción) de lo próximo que toca hacer, o None."""
        for i, etapa in enumerate(SECCIONES):
            if not progreso.etapa_desbloqueada(self.p, SECCIONES, i):
                return None
            if progreso.etapa_saltada(self.p, etapa["id"]) or progreso.etapa_omitida(self.p, etapa["id"]):
                continue  # ya la superó con el examen de salto, o la dejó para después
            for lec in etapa["lecciones"]:
                if not progreso.leccion_completada(self.p, lec["id"]):
                    return lec["titulo"], lambda e=etapa, l=lec: self.app.ir_leccion(e, l)
            if not progreso.proyecto_desbloqueado(self.p, SECCIONES, i):
                return "Reto relámpago", lambda e=etapa: self.app.ir_relampago(e)
            if not progreso.proyecto_aprobado(self.p, etapa["id"]):
                return (f"Proyecto final: {etapa['proyecto']['titulo']}",
                        lambda e=etapa: self.app.ir_proyecto(e))
        return None

    # ── tarjetas de etapa ────────────────────────────────────────────────
    def _tarjeta_etapa(self, cont, i, etapa):
        p = self.p
        abierta = progreso.etapa_desbloqueada(p, SECCIONES, i)
        color = etapa["color"] if abierta else C["bloqueado"]
        t = Tarjeta(cont, padding=0)
        t.pack(fill="x", padx=px(24), pady=px(8))
        tk.Frame(t, bg=color, width=px(8)).pack(side="left", fill="y")
        dentro = tk.Frame(t, bg=C["tarjeta"], padx=px(18), pady=px(14))
        dentro.pack(side="left", fill="both", expand=True)

        cab = tk.Frame(dentro, bg=C["tarjeta"])
        cab.pack(fill="x")
        izq = tk.Frame(cab, bg=C["tarjeta"])
        izq.pack(side="left", fill="x", expand=True)
        etiqueta(izq, f"SECCIÓN {etapa['numero']}", "peque_negrita", fg=color).pack(anchor="w")
        etiqueta(izq, etapa["titulo"], "subtitulo", fg=C["texto"] if abierta else C["suave"]).pack(anchor="w")
        etiqueta(izq, etapa["descripcion"], "peque", fg=C["suave"]).pack(anchor="w")
        if etapa.get("librerias"):
            etiqueta(izq, "Ciencia de datos · NumPy y Pandas",
                     "peque_negrita", fg=color).pack(anchor="w")
        insignia = tk.Label(cab, text=etapa["nivel"]["nombre"], font=F["peque_negrita"],
                            bg=mezclar(color, "#FFFFFF", .82), fg=mezclar(color, "#000000", .3),
                            padx=px(10), pady=px(4))
        insignia.pack(side="right", anchor="n")

        if not abierta:
            etiqueta(dentro, f"Se abre con el proyecto de la Sección {etapa['numero'] - 1}.",
                     "peque", fg=C["suave"]).pack(anchor="w", pady=(px(10), px(0)))
        self._opcion_salto(dentro, i, etapa)

        nodos = []   # (marca, título, subtítulo, estado, acción)
        siguiente_marcada = False
        for j, lec in enumerate(etapa["lecciones"]):
            hecha = progreso.leccion_completada(p, lec["id"])
            libre = progreso.leccion_desbloqueada(p, SECCIONES, i, j)
            actual = libre and not hecha and not siguiente_marcada
            siguiente_marcada |= actual
            nodos.append((str(j + 1), lec["titulo"], f"~{lec['minutos']} min",
                          "hecha" if hecha else "actual" if actual else "libre" if libre else "bloqueada",
                          (lambda l=lec: self.app.ir_leccion(etapa, l)) if libre else None))
        relampago_libre = progreso.relampago_desbloqueado(p, SECCIONES, i)
        reg = p["relampago"].get(etapa["id"])
        if reg and reg.get("por_salto"):
            sub = "Superado con examen"
        elif reg:
            sub = f"{'★' * reg['estrellas']}{'☆' * (3 - reg['estrellas'])} · {reg['mejor']} pts"
        else:
            sub = "Con tiempo"
        if reg and not reg.get("por_salto"):   # ya jugó el relámpago: el nodo pasa a ser el legendario
            leg = p.get("legendario", {}).get(etapa["id"])
            if leg and "puntos" in leg:
                sub_l = f"Récord: {leg['puntos']} pts"
                estado_l = "legendario_ok" if leg.get("superado") else "legendario"
            else:
                sub_l, estado_l = f"Puntos dobles · {LEGENDARIO_SEGUNDOS} s", "legendario_nuevo"
            nodos.append(("rayo", "Reto legendario", sub_l, estado_l,
                          lambda: self.app.ir_relampago(etapa, legendario=True)))
        else:
            nodos.append(("rayo", "Reto relámpago", sub,
                          "relampago_ok" if reg else "actual" if relampago_libre else "bloqueada",
                          (lambda: self.app.ir_relampago(etapa)) if relampago_libre else None))
        proyecto_libre = progreso.proyecto_desbloqueado(p, SECCIONES, i)
        aprobado = progreso.proyecto_aprobado(p, etapa["id"])
        nota = p["examenes"].get(etapa["id"], {}).get("mejor_nota", 0)
        nodos.append(("★", f"Proyecto: {etapa['proyecto']['titulo']}",
                      f"Mejor nota: {round(nota * 100)} %" if nota else "3 partes",
                      "proyecto_ok" if aprobado else "actual" if proyecto_libre else "bloqueada",
                      (lambda: self.app.ir_proyecto(etapa)) if proyecto_libre else None))
        self._camino(dentro, nodos, color)

    def _opcion_salto(self, dentro, i, etapa):
        """«¿Ya sabes los temas anteriores? Salta hasta aquí»: el botón va en la sección
        a la que se quiere LLEGAR (nunca en la primera ni en la que se está haciendo)."""
        p = self.p
        if progreso.etapa_saltada(p, etapa["id"]):
            tk.Label(dentro, text="  ✓ Superada con el examen de salto  ", font=F["peque_negrita"],
                     bg=C["exito_claro"], fg=C["exito_texto"]).pack(anchor="w", pady=(px(10), px(0)))
            return
        if progreso.etapa_omitida(p, etapa["id"]):
            tk.Label(dentro, text="  Omitida por ahora: faltan NumPy y Pandas  ", font=F["peque_negrita"],
                     bg=C["calido_fondo"], fg=C["calido_texto"]).pack(anchor="w", pady=(px(10), px(0)))
            return
        desde = progreso.primera_pendiente(p, SECCIONES)
        if desde is None or i <= desde:
            return
        # Se saltan las secciones desde+1 … i (numeradas desde 1) para llegar a esta.
        etapas, preguntas = self.app.preguntas_salto(i - 1)
        if desde + 1 == i:
            temas = f"de la Sección {i}"
        else:
            temas = f"de las Secciones {desde + 1} a {i}"
        fila = tk.Frame(dentro, bg=C["tarjeta"])
        fila.pack(anchor="w", pady=(px(10), px(0)))
        boton_suave(fila, f"¿Ya sabes los temas {temas}? Salta hasta aquí  →", lambda: self.app.ir_salto(i - 1),
                    fuente=F["peque_negrita"], padx=px(12), pady=px(5)).pack(side="left")
        etiqueta(fila, f"{len(preguntas)} preguntas · aprobado: 75 %", "peque",
                 fg=C["suave"]).pack(side="left", padx=px(10))

    def _camino(self, parent, nodos, color):
        """La fila de nodos de una sección (lecciones, reto y proyecto) dibujada en un solo
        Canvas: con un widget por cada círculo y cada texto, la pantalla de inicio tenía
        cientos de piezas y tardaba segundos en aparecer."""
        cv = tk.Canvas(parent, bg=C["tarjeta"], highlightthickness=0, height=px(130))
        cv.pack(fill="x", pady=(px(12), px(0)))
        tam = px(58)

        def dibujar(_e=None):
            ancho = cv.winfo_width()
            if ancho < 50:
                return
            cv.delete("all")
            col, fondo = ancho / len(nodos), 0
            for j, (marca, titulo, sub, estado, comando) in enumerate(nodos):
                etq = f"nodo{j}"
                x0, cx = col * j, col * (j + .5)
                izq, arriba = cx - tam / 2, px(5)
                relleno = {"hecha": C["exito"], "proyecto_ok": C["amarillo"], "relampago_ok": C["naranja"],
                           "actual": color, "libre": mezclar(color, "#FFFFFF", .35),
                           "bloqueada": C["bloqueado"], "legendario": COLOR_LEGENDARIO,
                           "legendario_nuevo": COLOR_LEGENDARIO,
                           "legendario_ok": mezclar(COLOR_LEGENDARIO, "#000000", .3)}[estado]
                zona = cv.create_rectangle(x0, 0, x0 + col, 1, fill=C["tarjeta"], outline="", tags=etq)
                if estado == "actual":
                    cv.create_oval(izq - px(4), arriba - px(4), izq + tam + px(4), arriba + tam + px(4),
                                   outline=color, width=px(3), tags=etq)
                cv.create_oval(izq, arriba + px(3), izq + tam, arriba + tam + px(3),
                               fill=mezclar(relleno, "#000000", .2), outline="", tags=etq)
                cv.create_oval(izq, arriba, izq + tam, arriba + tam, fill=relleno, outline="", tags=etq)
                cy = arriba + tam / 2
                if estado == "hecha":
                    marca = "✓"
                if marca == "rayo":   # rayo dibujado: sin depender de fuentes con emojis
                    s = px(1)
                    cv.create_polygon(cx + 3 * s, cy - 17 * s, cx - 10 * s, cy + 3 * s, cx - s, cy + 3 * s,
                                      cx - 4 * s, cy + 17 * s, cx + 10 * s, cy - 4 * s, cx + s, cy - 4 * s,
                                      fill=C["amarillo"] if estado == "legendario_ok" else "#FFFFFF",
                                      outline="", tags=etq)
                    if estado == "legendario_nuevo":   # recién desbloqueado
                        x1, y1 = cx + tam * .12, arriba - px(7)
                        cv.create_rectangle(x1, y1, x1 + px(44), y1 + px(16), fill=C["naranja"], outline="", tags=etq)
                        cv.create_text(x1 + px(22), y1 + px(8), text="NUEVO", fill="#FFFFFF", tags=etq,
                                       font=(F["_familia"], fpt(7), "bold"))
                else:
                    cv.create_text(cx, cy, text=marca, fill="#FFFFFF", tags=etq,
                                   font=(F["_familia"], fpt(20 if marca != "★" else 22), "bold"))
                t1 = cv.create_text(cx, arriba + tam + px(8), text=titulo, anchor="n", justify="center",
                                    width=min(col - px(6), px(125)), font=F["peque_negrita"], tags=etq,
                                    fill=C["texto"] if estado != "bloqueada" else C["suave"])
                t2 = cv.create_text(cx, cv.bbox(t1)[3] + px(1), text=sub, anchor="n", justify="center",
                                    width=col - px(6), font=F["peque"], fill=C["suave"], tags=etq)
                abajo = cv.bbox(t2)[3]
                cv.coords(zona, x0, 0, x0 + col, abajo)
                fondo = max(fondo, abajo)
                if comando:
                    def al_clic(_e, comando=comando):
                        sonido.reproducir("clic")
                        comando()
                    cv.tag_bind(etq, "<Button-1>", al_clic)
                    cv.tag_bind(etq, "<Enter>", lambda _e: cv.configure(cursor="hand2"))
                    cv.tag_bind(etq, "<Leave>", lambda _e: cv.configure(cursor=""))
            cv.configure(height=fondo + px(4))

        cv.bind("<Configure>", dibujar)

    def al_enter(self):
        sig = self._siguiente_leccion()
        if sig:
            sig[1]()
