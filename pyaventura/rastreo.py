"""Ejecución PASO A PASO: corre el código del estudiante en un proceso aparte con
sys.settrace y anota, en cada línea, las variables y lo que se lleva impreso.
La pantalla después permite avanzar y retroceder por esos pasos."""
import json

from pathlib import Path

from .ejecutor import ejecutar

MAX_PASOS = 400

_ENVOLTORIO_PASOS = r'''
import sys, builtins, json, traceback, types

MAX = __MAX__
pasos = []
salida = []
total = [0]
cortado = [False]
real_err = sys.stderr

class _Corte(BaseException):
    pass

class _Captura:
    def write(self, s):
        total[0] += len(s)
        if total[0] > 20000:
            raise _Corte()
        salida.append(s)
        return len(s)
    def flush(self):
        pass

sys.stdout = _Captura()

def _input(mensaje=""):
    linea = sys.stdin.readline()
    if not linea:
        raise EOFError("no hay más datos de entrada")
    return linea.rstrip("\r\n")

builtins.input = _input
sys.path.insert(0, sys.argv[2])

def _valor(v, prof=0):
    try:
        if isinstance(v, types.ModuleType):
            return None
        if isinstance(v, (types.FunctionType, types.BuiltinFunctionType)):
            return "función " + getattr(v, "__name__", "") + "()"
        if isinstance(v, type):
            return "clase " + v.__name__
        if isinstance(v, types.GeneratorType):
            return "generador"
        if type(v).__module__ == "__main__" and hasattr(v, "__dict__") and prof < 2:
            campos = ", ".join("%s=%s" % (k, _valor(x, prof + 1)) for k, x in vars(v).items())
            texto = "%s(%s)" % (type(v).__name__, campos)
        else:
            texto = repr(v)
    except BaseException:
        texto = "?"
    return texto if len(texto) <= 80 else texto[:77] + "..."

def _variables(d):
    r = {}
    for k, v in d.items():
        if k.startswith("__") or k.startswith(".") or k in ("_input",):
            continue
        t = _valor(v)
        if t is not None:
            r[k] = t
    return r

def _anotar(frame, evento, arg):
    if len(pasos) >= MAX:
        cortado[0] = True
        raise _Corte()
    funcion = frame.f_code.co_name
    paso = {"l": frame.f_lineno, "e": evento, "o": len("".join(salida)),
            "f": "" if funcion == "<module>" else funcion,
            "v": _variables(frame.f_locals)}
    if funcion != "<module>":
        paso["g"] = _variables(frame.f_globals)
    if evento == "return":
        paso["r"] = _valor(arg)
    elif evento == "line":
        d = _desglose_de(frame)
        if d:
            paso["d"] = d
    pasos.append(paso)

_lineas = sys.argv[1].split("\n")
_sentencias = {}
try:
    for _n in ast.walk(ast.parse(sys.argv[1])):
        if isinstance(_n, ast.stmt) and _n.lineno not in _sentencias:
            _sentencias[_n.lineno] = _n
except SyntaxError:
    pass

def _desglose_de(frame):
    st = _sentencias.get(frame.f_lineno)
    if st is None:
        return None
    try:
        return desglosar(st, _lineas[frame.f_lineno - 1], frame.f_globals, frame.f_locals)
    except Exception:
        return None

def _traza(frame, evento, arg):
    if frame.f_code.co_filename != "<tu_codigo>":
        return None
    if frame.f_code.co_name in ("<listcomp>", "<dictcomp>", "<setcomp>", "<genexpr>"):
        return None
    if evento == "line" or (evento == "return" and frame.f_code.co_name != "<module>"):
        _anotar(frame, evento, arg)
    return _traza

_codigo = sys.argv[1]
error = None
espacio = {"__name__": "__main__"}
try:
    compilado = compile(_codigo, "<tu_codigo>", "exec")
    sys.settrace(_traza)
    exec(compilado, espacio)
except SystemExit:
    pass
except _Corte:
    pass
except BaseException as e:
    linea = e.lineno if isinstance(e, SyntaxError) else None
    if linea is None:
        for f in traceback.extract_tb(e.__traceback__):
            if f.filename == "<tu_codigo>":
                linea = f.lineno
    detalle = e.msg if isinstance(e, SyntaxError) else e
    error = (type(e).__name__, linea or "", str(detalle))
finally:
    sys.settrace(None)
texto = "".join(salida)
pasos.append({"l": None, "e": "fin", "o": len(texto), "f": "", "v": _variables(espacio)})
real_err.write("@@DATOS@@" + json.dumps({"pasos": pasos, "salida": texto, "cortado": cortado[0]}) + "@@FIN@@")
if error:
    real_err.write("@@ERROR@@%s|%s|%s" % error)
'''


# El proceso aparte no puede importar la app: se le pasa el código de desglose.py antes del rastreador.
_ENVOLTORIO_PASOS = (Path(__file__).with_name("desglose.py").read_text(encoding="utf-8")
                     + "\n" + _ENVOLTORIO_PASOS.replace("__MAX__", str(MAX_PASOS)))


def rastrear(codigo, entrada=""):
    """Devuelve (Resultado, datos) donde datos = {"pasos": [...], "salida": str, "cortado": bool}."""
    res = ejecutar(codigo, entrada, envoltorio=_ENVOLTORIO_PASOS, extra_tiempo=3)
    try:
        datos = json.loads(res.datos) if res.datos else None
    except ValueError:
        datos = None
    if datos is None:
        datos = {"pasos": [], "salida": res.salida, "cortado": False}
    return res, datos


def describir(paso, anterior=None):
    """Frase corta que explica un paso."""
    if paso["e"] == "fin":
        return "Fin del programa."
    donde = f" (dentro de {paso['f']})" if paso["f"] else ""
    if paso["e"] == "return":
        return f"{paso['f']} devuelve {paso.get('r', 'None')}."
    return f"Siguiente: línea {paso['l']}{donde}."


def vista(pasos):
    """Lista de (índice del paso, sub-paso del desglose o None). Las líneas con una
    operación combinada se recorren de a una operación por vez."""
    v = []
    for i, paso in enumerate(pasos):
        v.append((i, None))
        for k in range(1, len(paso.get("d") or [])):
            v.append((i, k))
    return v
