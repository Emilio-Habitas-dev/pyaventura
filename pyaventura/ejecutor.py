"""Ejecuta el código de los estudiantes en un proceso aparte.

- Límite de tiempo (bucles infinitos) y de salida (prints sin fin).
- input() lee de los datos de prueba, sin mostrar el mensaje de la pregunta,
  así la comprobación solo mira lo que el programa imprime con print().
- Los errores se traducen a mensajes amigables en español.
"""
import os
import queue
import re
import subprocess
import sys
import threading
from dataclasses import dataclass

from .config import LIBRERIAS, PRACTICA, TIEMPO_MAX_DATOS, TIEMPO_MAX_PROGRAMA

_ENVOLTORIO = r'''
import sys, builtins, traceback

class _Demasiado(Exception):
    pass

class _Limitada:
    def __init__(self, real, limite=20000):
        self.real, self.limite, self.n = real, limite, 0
    def write(self, s):
        self.n += len(s)
        if self.n > self.limite:
            raise _Demasiado("demasiada salida")
        return self.real.write(s)
    def flush(self):
        self.real.flush()

sys.stdout = _Limitada(sys.stdout)

def _input(mensaje=""):
    linea = sys.stdin.readline()
    if not linea:
        raise EOFError("no hay más datos de entrada")
    return linea.rstrip("\r\n")

builtins.input = _input
sys.path.insert(0, sys.argv[2])  # NumPy/Pandas instalados por la app
_codigo = sys.argv[1]
try:
    exec(compile(_codigo, "<tu_codigo>", "exec"), {"__name__": "__main__"})
except SystemExit:
    pass
except BaseException as e:
    linea = e.lineno if isinstance(e, SyntaxError) else None
    if linea is None:
        for f in traceback.extract_tb(e.__traceback__):
            if f.filename == "<tu_codigo>":
                linea = f.lineno
    nombre = "SalidaExcesiva" if isinstance(e, _Demasiado) else type(e).__name__
    try:
        sys.stdout.flush()
    except BaseException:
        pass
    detalle = e.msg if isinstance(e, SyntaxError) else e
    sys.stderr.write("\n@@ERROR@@%s|%s|%s" % (nombre, linea or "", detalle))
'''

ERRORES_AMIGABLES = {
    "SyntaxError": "Python no entiende cómo está escrito. Revisa paréntesis, comillas y los dos puntos (:).",
    "IndentationError": "La sangría (espacios al inicio de la línea) no está bien. Dentro de if, for, while o def usa 4 espacios.",
    "TabError": "Mezclaste tabulaciones y espacios. Usa solo espacios (4 por nivel).",
    "NameError": "Usaste un nombre que Python no conoce. ¿Está bien escrito? ¿Creaste la variable antes de usarla?",
    "TypeError": "Estás mezclando tipos que no combinan (por ejemplo texto + número). Usa int() o str() para convertir.",
    "ValueError": "Un valor no sirve para esa operación, por ejemplo int(\"hola\").",
    "ZeroDivisionError": "¡No se puede dividir entre cero!",
    "IndexError": "Pediste una posición que no existe. Recuerda: las posiciones empiezan en 0.",
    "KeyError": "Esa clave no existe en el diccionario.",
    "AttributeError": "Ese dato no tiene esa función o método. Revisa cómo lo escribiste.",
    "ModuleNotFoundError": "Esa librería no está instalada. NumPy y Pandas se instalan desde la Sección 6.",
    "PermissionError": "Por seguridad, tu programa solo puede crear, cambiar o borrar archivos en su carpeta de "
                       "práctica, y no puede ejecutar otros programas.",
    "EOFError": "Tu programa usó input() más veces de las que había datos.",
    "RecursionError": "Una función se llamó a sí misma demasiadas veces.",
    "Demasiados trazos": "El dibujo tiene demasiados trazos. ¿Hay un bucle que nunca termina?",
    "SalidaExcesiva": "Tu programa imprimió muchísimo texto. ¿Hay un bucle que nunca termina?",
    "TiempoAgotado": "Tu programa tardó más de {seg} segundos. ¿Hay un bucle que nunca termina?",
}


@dataclass
class Resultado:
    salida: str = ""
    error: str = ""          # tipo de error ("" si todo salió bien)
    linea: str = ""
    detalle: str = ""
    datos: str = ""          # información extra del envoltorio (paso a paso, dibujos)

    @property
    def ok(self):
        return not self.error

    def mensaje_error(self):
        if not self.error:
            return ""
        amigable = ERRORES_AMIGABLES.get(self.error, "Ocurrió un error al ejecutar tu programa.")
        if self.error == "TiempoAgotado":
            amigable = amigable.format(seg=self.detalle or int(TIEMPO_MAX_PROGRAMA))
        donde = f" (línea {self.linea})" if self.linea else ""
        extra = f"\n{self.error}: {self.detalle}" if self.detalle and self.error not in ("TiempoAgotado", "SalidaExcesiva", "Demasiados trazos") else ""
        return f"{amigable}{donde}{extra}"


# Con «-I» Python ignora PYTHONIOENCODING: en Windows la salida saldría en cp1252 y las
# tildes se romperían («Día» → «D�a»). Cada proceso pasa sus flujos a UTF-8 al empezar.
_UTF8 = ("import sys as _s\n"
         "for _f in (_s.stdin, _s.stdout, _s.stderr):\n"
         "    _f.reconfigure(encoding='utf-8', errors='replace')\n")

# Protección de la computadora: el programa del estudiante corre en su carpeta de práctica.
# Ahí puede crear, cambiar y borrar archivos; fuera de ella solo puede leer, y no puede
# ejecutar otros programas. Lo vigila un «audit hook» de Python: se consulta antes de cada
# operación y el código del estudiante no lo puede quitar.
_PROTECCION = r'''
import os as _os, sys as _sy
_sy.dont_write_bytecode = True
# NumPy y Pandas se cargan antes de activar la vigilancia: al cargarse, en Windows consultan
# el sistema (versión, registro) y eso no es código del estudiante.
_sy.path.insert(0, _sy.argv[2])
for _m in ("numpy", "pandas"):
    if _m in _sy.argv[1]:
        try:
            __import__(_m)
        except Exception:
            pass
_PRACTICA = _os.path.normcase(_os.path.realpath(_os.environ.get("PYAVENTURA_PRACTICA") or _os.getcwd()))

def _dentro(ruta):
    try:
        r = _os.path.normcase(_os.path.realpath(_os.fsdecode(_os.fspath(ruta))))
    except Exception:
        return False
    return r == _PRACTICA or r.startswith(_PRACTICA + _os.sep)

_CAMBIAN = {"os.remove", "os.rmdir", "os.rename", "os.replace", "os.mkdir", "os.truncate", "os.chmod",
            "os.chown", "os.link", "os.symlink", "os.utime", "shutil.rmtree", "os.setxattr",
            "os.removexattr", "shutil.chown"}
_EJECUTAN = ("os.system", "os.exec", "os.posix_spawn", "os.spawn", "os.fork", "os.forkpty", "os.kill",
             "os.killpg", "subprocess.Popen", "pty.spawn", "os.startfile")
# Registro de Windows: leerlo está permitido; cambiarlo, no.
_REGISTRO = {"winreg.CreateKey", "winreg.DeleteKey", "winreg.DeleteValue", "winreg.SetValue", "winreg.SaveKey",
             "winreg.LoadKey", "winreg.ConnectRegistry"}
_ESCRIBE = _os.O_WRONLY | _os.O_RDWR | _os.O_CREAT | _os.O_TRUNC | getattr(_os, "O_APPEND", 0)

def _vigilar(evento, args):
    if evento == "open":
        ruta, banderas = args[0], args[2] if len(args) > 2 else 0
        modo = args[1] if len(args) > 1 else None
        escribe = (isinstance(modo, str) and any(c in modo for c in "wax+")) or (
            isinstance(banderas, int) and banderas & _ESCRIBE)
        if escribe and not isinstance(ruta, int) and not _dentro(ruta):
            raise PermissionError("tu programa no puede escribir archivos fuera de su carpeta de práctica")
    elif evento in _CAMBIAN:
        rutas = [a for a in args[:2] if isinstance(a, (str, bytes, _os.PathLike))]
        if not all(_dentro(r) for r in rutas):
            raise PermissionError("tu programa no puede borrar ni cambiar archivos fuera de su carpeta de práctica")
    elif evento.startswith(_EJECUTAN):
        raise PermissionError("tu programa no puede ejecutar otros programas")
    elif evento in _REGISTRO:
        raise PermissionError("tu programa no puede cambiar la configuración de la computadora")

_sy.addaudithook(_vigilar)
del _vigilar
'''


def _entorno():
    """Variables para el proceso del estudiante: su carpeta de práctica (también como
    carpeta temporal, para que tempfile funcione dentro de ella)."""
    PRACTICA.mkdir(parents=True, exist_ok=True)
    carpeta = str(PRACTICA)
    return dict(os.environ, PYTHONIOENCODING="utf-8", PYAVENTURA_PRACTICA=carpeta,
                TMPDIR=carpeta, TEMP=carpeta, TMP=carpeta)


def ejecutar(codigo: str, entrada: str = "", envoltorio: str = _ENVOLTORIO, extra_tiempo: float = 0) -> Resultado:
    """`envoltorio` permite otros modos (paso a paso, dibujo): deben escribir en stderr
    «@@DATOS@@» + texto antes del posible «@@ERROR@@»."""
    if entrada and not entrada.endswith("\n"):
        entrada += "\n"
    extra = {}
    if os.name == "nt":
        extra["creationflags"] = 0x08000000  # CREATE_NO_WINDOW
    entorno = _entorno()
    usa_datos = re.search(r"\b(numpy|pandas)\b", codigo) is not None
    limite = (TIEMPO_MAX_DATOS if usa_datos else TIEMPO_MAX_PROGRAMA) + extra_tiempo
    try:
        proc = subprocess.run(
            [sys.executable, "-I", "-c", _UTF8 + _PROTECCION + envoltorio, codigo, str(LIBRERIAS)],
            input=entrada, capture_output=True, text=True, encoding="utf-8",
            errors="replace", timeout=limite,
            cwd=str(PRACTICA), env=entorno, **extra)
    except subprocess.TimeoutExpired as e:
        salida = e.stdout.decode("utf-8", "replace") if isinstance(e.stdout, bytes) else (e.stdout or "")
        return Resultado(salida=salida[-3000:], error="TiempoAgotado", detalle=str(int(limite)))
    return _resultado(proc.stdout, proc.stderr, proc.returncode)


def _resultado(salida, errores, codigo_salida):
    res = Resultado(salida=salida)
    if "@@DATOS@@" in errores:
        errores, datos = errores.split("@@DATOS@@", 1)
        res.datos, _, resto = datos.partition("@@FIN@@")
        errores += resto
    if "@@ERROR@@" in errores:
        tipo, linea, detalle = errores.split("@@ERROR@@", 1)[1].split("|", 2)
        res.error, res.linea, res.detalle = tipo, linea, detalle.strip()
    elif codigo_salida != 0:
        res.error, res.detalle = "Error", errores.strip()[-300:]
    return res


def _cambiar(texto, viejo, nuevo):
    if viejo not in texto:
        raise RuntimeError("No se pudo preparar el modo terminal: " + viejo)
    return texto.replace(viejo, nuevo)


# Zona libre: el programa corre como en una terminal. input() muestra su pregunta y
# espera lo que la persona escribe; la salida se envía al instante (sin esperar al
# final). Lo que lee input() vuelve marcado entre \x01 y \x02 para verlo de otro color.
_ENVOLTORIO_TERMINAL = _cambiar(_cambiar(_cambiar(
    _ENVOLTORIO,
    "        return self.real.write(s)\n",
    "        r = self.real.write(s)\n        self.real.flush()\n        return r\n"),
    'def _input(mensaje=""):\n    linea = sys.stdin.readline()',
    'def _input(mensaje=""):\n    sys.stdout.write(str(mensaje))\n    linea = sys.stdin.readline()'),
    r'    return linea.rstrip("\r\n")',
    r'''    valor = linea.rstrip("\r\n")
    sys.stdout.write("\x01" + valor + "\x02\n")
    return valor''')


class ProgramaTerminal:
    """Un programa que corre mientras la persona le escribe sus datos (Zona libre).
    Sin límite de tiempo (espera a que escriban): se detiene con detener()."""

    def __init__(self, codigo, entrada=""):
        extra = {"creationflags": 0x08000000} if os.name == "nt" else {}
        self.proc = subprocess.Popen(
            [sys.executable, "-I", "-c", _UTF8 + _PROTECCION + _ENVOLTORIO_TERMINAL, codigo, str(LIBRERIAS)],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            cwd=str(PRACTICA), env=_entorno(), **extra)
        self._cola = queue.Queue()
        self._errores = []
        self._fin = threading.Event()
        self.detenido = False
        threading.Thread(target=self._leer_salida, daemon=True).start()
        threading.Thread(target=lambda: self._errores.append(self.proc.stderr.read()), daemon=True).start()
        for linea in entrada.splitlines():   # primero, los datos ya escritos
            self.escribir(linea)

    def _leer_salida(self):
        import codecs
        decodificar = codecs.getincrementaldecoder("utf-8")("replace").decode
        while True:
            trozo = os.read(self.proc.stdout.fileno(), 4096)
            if not trozo:
                break
            self._cola.put(decodificar(trozo))
        self._cola.put(decodificar(b"", final=True))
        self._fin.set()

    def escribir(self, linea):
        try:
            self.proc.stdin.write((linea + "\n").encode("utf-8"))
            self.proc.stdin.flush()
        except (OSError, ValueError):
            pass   # el programa ya terminó

    def leer(self):
        """Lo que el programa mostró desde la última vez (sin esperar)."""
        partes = []
        while not self._cola.empty():
            partes.append(self._cola.get_nowait())
        return "".join(partes)

    def termino(self):
        return self._fin.is_set() and self.proc.poll() is not None

    def detener(self):
        if self.proc.poll() is None:
            self.detenido = True
            self.proc.kill()

    def resultado(self):
        """Cuando termina: el error (si hubo), igual que ejecutar()."""
        self.proc.wait()
        for _ in range(50):          # el hilo de stderr termina justo después
            if self._errores:
                break
            threading.Event().wait(0.01)
        errores = self._errores[0].decode("utf-8", "replace") if self._errores else ""
        return _resultado("", errores, self.proc.returncode)


def normalizar(texto: str) -> str:
    lineas = [l.rstrip() for l in texto.replace("\r\n", "\n").split("\n")]
    return "\n".join(lineas).strip("\n")


# ── Comparación tolerante ─────────────────────────────────────────────────
# Para niños, «3+4» y «3 + 4» son la misma respuesta. Se acepta la diferencia
# pero se avisa con amabilidad cómo lo escribe Python exactamente.
_TILDES = str.maketrans("áéíóúüÁÉÍÓÚÜñÑ", "aeiouuAEIOUUnN")
# Quita signos de puntuación, salvo puntos/comas entre números (3.5, [1,4,5]).
_SIGNOS = re.compile(r"(?<!\d)[.,]|[.,](?!\s*\d)|[;:!¡?¿]")
_TOLERANCIAS = [  # se aplican en este orden
    ("signos", lambda s: re.sub(r"\s+", " ", _SIGNOS.sub(" ", s)).strip()),
    # Espacios: «3+4» = «3 + 4» y «2min» = «2 min», pero los espacios ENTRE dos
    # números sí importan: «[2 4 6]» ≠ «[246]».
    ("espacios", lambda s: re.sub(r"(?<!\d)\s+|\s+(?!\d)", "", s)),
    ("mayúsculas", str.lower),
    ("tildes", lambda s: s.translate(_TILDES)),
]


def _es_codigo(s):
    """True/False/None, o cualquier cosa con símbolos de código: ahí Python
    distingue mayúsculas y minúsculas, así que no se perdonan."""
    return bool(re.search(r"\b(True|False|None)\b|[()\[\]{}=<>+\-*/%_]", s))


def _base(s):
    return re.sub(r"\s+", " ", s.strip()).replace('"', "'")


def comparar(dada: str, esperada: str):
    """Devuelve (correcta, lista de tolerancias usadas)."""
    a, b = _base(dada), _base(esperada)

    def iguales(nombres):
        x, y = a, b
        for nombre, f in _TOLERANCIAS:
            if nombre in nombres:
                x, y = f(x), f(y)
        return x == y

    todas = [n for n, _ in _TOLERANCIAS]
    if _es_codigo(b):
        # En código las mayúsculas importan: true/false/print ≠ True/False/Print
        todas.remove("mayúsculas")
    if not iguales(todas):
        return False, []
    # quedarse solo con las tolerancias que realmente hicieron falta
    usadas = list(todas)
    for nombre in todas:
        sin = [n for n in usadas if n != nombre]
        if iguales(sin):
            usadas = sin
    return True, usadas


_FRASES = {"espacios": "los espacios", "mayúsculas": "las mayúsculas", "tildes": "las tildes",
           "signos": "los signos", "líneas extra": "las líneas extra (para pedir datos usa input(\"mensaje\"))"}


def nota_tolerancia(usadas, forma_correcta):
    if not usadas:
        return ""
    frases = [_FRASES.get(u, u) for u in usadas]
    cosas = frases[0] if len(frases) == 1 else ", ".join(frases[:-1]) + " y " + frases[-1]
    return f"Detalle: ojo con {cosas}. El resultado esperado era exactamente:\n{forma_correcta}"


# Líneas que un estudiante suele imprimir para pedir datos («Escribe tu nombre:»).
_PIDE_DATOS = re.compile(r"(:|\?)\s*$|\b(escrib|ingres|introduc|dime|dame|digita|cu[aá]l|cu[aá]nt|pon |elige)",
                         re.IGNORECASE)


def comparar_salida(obtenida: str, esperada: str):
    """Compara la salida de un programa línea por línea, con tolerancia."""
    la = [l for l in normalizar(obtenida).split("\n") if l.strip()]
    lb = [l for l in normalizar(esperada).split("\n") if l.strip()]

    def iguales(lineas):
        if len(lineas) != len(lb):
            return None
        usadas = []
        for x, y in zip(lineas, lb):
            ok, u = comparar(x, y)
            if not ok:
                return None
            usadas += [n for n in u if n not in usadas]
        return usadas

    usadas = iguales(la)
    if usadas is not None:
        return True, usadas
    # Lo que importa es el resultado: se ignoran las líneas que solo piden datos.
    sin_avisos = [l for l in la if not (_PIDE_DATOS.search(l) and not any(comparar(l, y)[0] for y in lb))]
    if len(sin_avisos) < len(la):
        usadas = iguales(sin_avisos)
        if usadas is not None:
            return True, usadas + ["líneas extra"]
    return False, []


def _programa_resultado(contexto, respuesta):
    """Programa que ejecuta `respuesta` (expresión o instrucción) después de
    `contexto` e imprime su resultado: lo que dé, no cómo esté escrito."""
    return contexto + "\n" + f"""
import io as _io_, contextlib as _cl_
_src_ = {respuesta!r}
_buf_ = _io_.StringIO()
with _cl_.redirect_stdout(_buf_):
    try:
        _v_ = eval(compile(_src_, "<respuesta>", "eval"))
    except SyntaxError:
        _antes_ = dict(globals())
        exec(compile(_src_, "<respuesta>", "exec"))
        _nuevos_ = [k for k in globals() if not k.startswith("_")
                    and (k not in _antes_ or globals()[k] is not _antes_[k])]
        _v_ = globals()[_nuevos_[-1]] if _nuevos_ else None
_out_ = _buf_.getvalue().strip()
print(_out_ if (_v_ is None and _out_) else repr(_v_))
"""


def mismo_resultado(item, respuesta):
    """Para preguntas de código (expresiones o huecos ___): ¿la respuesta del
    estudiante produce el mismo resultado que la correcta? Así se aceptan
    formas distintas de escribirla (minutos = t // 60, int(t / 60), ...)."""
    respuesta = respuesta.strip()
    if not respuesta:
        return False
    correcta = item["respuestas"][0]
    if item.get("codigo") and "___" in item["codigo"]:
        def correr(r):
            return ejecutar(item["codigo"].replace("___", r), item.get("entrada", ""))
    elif "contexto" in item:
        if re.fullmatch(r"-?\d+(\.\d+)?", respuesta):
            return False  # se pide la operación, no solo el número final
        def correr(r):
            return ejecutar(_programa_resultado(item["contexto"], r))
    else:
        return False
    mio, esperado = correr(respuesta), correr(correcta)
    return mio.ok and esperado.ok and normalizar(mio.salida) == normalizar(esperado.salida)


def _sin_comentarios(codigo):
    return "\n".join(re.sub(r"#.*$", "", l) for l in codigo.splitlines())


def requisitos_faltantes(codigo: str, requiere):
    limpio = _sin_comentarios(codigo)
    return [r for r in requiere if not any(alt in limpio for alt in r.split("|"))]


@dataclass
class Comprobacion:
    ok: bool
    mensaje: str
    pasadas: int = 0
    total: int = 0
    salida: str = ""
    tipo: str = ""        # "salida" (no coincide), "error", "requisito" o "vacio"
    entrada: str = ""     # datos usados en la prueba que falló
    esperado: str = ""
    obtenido: str = ""
    sugerencia: str = ""  # explicación amable de QUÉ no coincide
    entrada_cruda: str = ""  # datos de la prueba que falló, tal cual (para «Ejecutar»)


_NUMERO = re.compile(r"-?\d+(?:\.\d+)?")


def _lista(nums):
    return " y ".join(nums) if len(nums) <= 2 else ", ".join(nums)


def diagnosticar(obtenido: str, esperado: str) -> str:
    """Compara la salida con la esperada y explica la diferencia con palabras
    sencillas: falta texto, el número no coincide, sobran líneas..."""
    lo = [l for l in normalizar(obtenido).split("\n") if l.strip()]
    le = [l for l in normalizar(esperado).split("\n") if l.strip()]
    if not lo:
        return "Tu programa no mostró nada. ¿Te faltó un print()?"
    if len(lo) != len(le):
        sobra = len(lo) > len(le)
        return (f"Tu programa mostró {len(lo)} línea{'s' if len(lo) != 1 else ''} y se esperaba"
                f"{'n' if len(le) != 1 else ''} {len(le)}. "
                + ("¿Sobra algún print() o se repite dentro de un bucle?" if sobra else "¿Te falta algún print()?"))
    for k, (o, e) in enumerate(zip(lo, le)):
        if comparar(o, e)[0]:
            continue
        donde = f"En la línea {k + 1}: " if len(le) > 1 else ""
        no, ne = _NUMERO.findall(o), _NUMERO.findall(e)
        texto_o, texto_e = _NUMERO.sub("#", o), _NUMERO.sub("#", e)
        solo_numeros = not _NUMERO.sub("", o).strip()
        if comparar(texto_o, texto_e)[0] and no != ne:
            if len(no) == len(ne):  # mencionar solo los números distintos
                no, ne = zip(*[(x, y) for x, y in zip(no, ne) if x != y])
            return donde + f"Falló un cálculo: salió {_lista(list(no))} y debía salir {_lista(list(ne))}."
        if no and no == ne:
            return donde + f"¡El resultado es correcto! Solo cambia el texto: debe decir exactamente «{e}»."
        primero = _NUMERO.search(e)
        if solo_numeros and primero and primero.start() > 0:
            etiqueta = e[:primero.start()].strip()
            return (donde + f"Falta escribir «{etiqueta}» antes del número, y además el número no coincide: "
                    f"salió {_lista(no)} y se esperaba {_lista(ne)}. Revisa el cálculo.")
        return donde + f"Debía decir «{e}» y tu programa mostró «{o}»."
    return ""


def comprobar(ejercicio: dict, codigo: str) -> Comprobacion:
    pruebas = ejercicio["pruebas"]
    if not codigo.strip():
        return Comprobacion(False, "Tu programa está vacío. ¡Escribe algo de código!", 0, len(pruebas),
                            tipo="vacio")
    detalles = []
    for i, prueba in enumerate(pruebas):
        res = ejecutar(codigo, prueba["entrada"])
        if not res.ok:
            return Comprobacion(False, res.mensaje_error(), i, len(pruebas), res.salida, tipo="error",
                                entrada=prueba["entrada"].replace("\n", ", "), entrada_cruda=prueba["entrada"])
        bien, usadas = comparar_salida(res.salida, prueba["salida"])
        if bien and usadas and not detalles:
            detalles = [nota_tolerancia(usadas, normalizar(prueba["salida"]))]
        if not bien:
            datos = prueba["entrada"].replace("\n", ", ") if prueba["entrada"] else "(ninguno)"
            obtenido = normalizar(res.salida) or "(nada)"
            esperado = normalizar(prueba["salida"]) or "(nada)"
            sugerencia = diagnosticar(res.salida, prueba["salida"])
            msg = (f"Prueba {i + 1} de {len(pruebas)} — datos escritos: {datos}\n"
                   f"Se esperaba:\n{esperado}\n\nTu programa mostró:\n{obtenido}\n\n{sugerencia}")
            return Comprobacion(False, msg, i, len(pruebas), res.salida, tipo="salida",
                                entrada=datos if prueba["entrada"] else "", esperado=esperado,
                                obtenido=obtenido, sugerencia=sugerencia, entrada_cruda=prueba["entrada"])
    faltan = requisitos_faltantes(codigo, ejercicio.get("requiere", []))
    if faltan:
        bonitos = ", ".join(f.replace("|", " o ") for f in faltan)
        return Comprobacion(False, f"¡El resultado es correcto! Pero este reto pide usar: {bonitos}",
                            len(pruebas), len(pruebas), tipo="requisito")
    mensaje = f"¡Pasaste las {len(pruebas)} pruebas!"
    if detalles:
        mensaje += "\n" + detalles[0]
    return Comprobacion(True, mensaje, len(pruebas), len(pruebas))


def en_segundo_plano(widget, funcion, al_terminar, *args):
    """Ejecuta `funcion(*args)` en un hilo y llama `al_terminar(resultado)` en el
    hilo de Tk. Así la ventana nunca se congela mientras corre el código."""
    cola = queue.Queue(maxsize=1)

    def trabajo():
        try:
            cola.put(funcion(*args))
        except Exception as e:  # nunca dejar la interfaz esperando
            cola.put(Resultado(error="Error", detalle=str(e)))

    threading.Thread(target=trabajo, daemon=True).start()

    def revisar():
        if not widget.winfo_exists():
            return
        try:
            res = cola.get_nowait()
        except queue.Empty:
            widget.after(60, revisar)
            return
        al_terminar(res)

    widget.after(60, revisar)
