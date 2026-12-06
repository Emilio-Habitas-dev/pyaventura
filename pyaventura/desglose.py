"""Desglose de operaciones combinadas, para el paso a paso.

Dada una línea como  print(int(a) * b + int(a + "0"))  y los valores de las
variables en ese momento, produce la secuencia de cálculo, una operación por vez:

    print(int(a) * b + int(a + '0'))
    print(int('7') * 3 + int('7' + '0'))     ← se reemplazan las variables
    print(7 * 3 + int('7' + '0'))
    print(21 + int('7' + '0'))
    print(21 + int('70'))
    print(21 + 70)
    print(91)

Solo se desglosa lo que no tiene efectos secundarios (operaciones, comparaciones,
índices y funciones «puras» como int, len o .upper()). Si la línea llama a input(),
a una función del estudiante o a algo que cambie datos (como append), no se desglosa:
calcularla dos veces podría cambiar lo que hace el programa.
Este archivo no importa nada de la app: se usa también dentro del proceso aparte."""
import ast
import copy
import re

PURAS = {"int", "float", "str", "len", "abs", "round", "max", "min", "sum", "sorted", "bool", "list",
         "range", "chr", "ord", "divmod", "pow", "tuple", "set", "reversed"}
METODOS_PUROS = {"upper", "lower", "strip", "lstrip", "rstrip", "title", "capitalize", "replace", "split",
                 "join", "count", "find", "index", "isdigit", "isalpha", "isalnum", "isupper", "islower",
                 "startswith", "endswith", "zfill", "swapcase", "get", "keys", "values", "items"}
_PROHIBIDOS = (ast.Lambda, ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp, ast.NamedExpr,
               ast.Await, ast.Yield, ast.YieldFrom, ast.Starred)
_SIMBOLO = {ast.Add: "+", ast.Sub: "-", ast.Mult: "*", ast.Div: "/", ast.FloorDiv: "//", ast.Mod: "%",
            ast.Pow: "**"}
MAX_PASOS_LINEA = 14


def _es_print(nodo):
    return isinstance(nodo, ast.Call) and isinstance(nodo.func, ast.Name) and nodo.func.id == "print"


def _seguro(expr):
    for x in ast.walk(expr):
        if isinstance(x, _PROHIBIDOS):
            return False
        if isinstance(x, ast.Call):
            f = x.func
            if isinstance(f, ast.Name) and (f.id in PURAS or f.id == "print"):
                continue
            if isinstance(f, ast.Attribute) and f.attr in METODOS_PUROS:
                continue
            return False
    return True


def partes(stmt, linea_texto):
    """(antes, expresión, después) de una sentencia, o None si no tiene una expresión para desglosar."""
    if isinstance(stmt, ast.Expr):
        return "", stmt.value, ""
    if isinstance(stmt, ast.Assign) and len(stmt.targets) == 1:
        return ast.unparse(stmt.targets[0]) + " = ", stmt.value, ""
    if isinstance(stmt, ast.AugAssign) and type(stmt.op) in _SIMBOLO:
        return f"{ast.unparse(stmt.target)} {_SIMBOLO[type(stmt.op)]}= ", stmt.value, ""
    if isinstance(stmt, ast.Return) and stmt.value is not None:
        return "return ", stmt.value, ""
    if isinstance(stmt, ast.If):
        palabra = "elif" if linea_texto.lstrip().startswith("elif") else "if"
        return palabra + " ", stmt.test, ":"
    if isinstance(stmt, ast.While):
        return "while ", stmt.test, ":"
    return None


def _hijos(nodo):
    """Los hijos que hay que calcular antes que el nodo, en orden de evaluación."""
    if isinstance(nodo, ast.Call):
        hijos = []
        if isinstance(nodo.func, ast.Attribute):
            hijos.append(nodo.func.value)
        return hijos + list(nodo.args) + [k.value for k in nodo.keywords]
    if isinstance(nodo, ast.JoinedStr):
        return [v.value for v in nodo.values if isinstance(v, ast.FormattedValue)]
    if isinstance(nodo, ast.Attribute):
        return [nodo.value]
    return [h for h in ast.iter_child_nodes(nodo) if isinstance(h, ast.expr)]


def _listo(nodo):
    return isinstance(nodo, ast.Constant) or (isinstance(nodo, ast.Name) and nodo.id.startswith("__v"))


_CALCULABLES = (ast.BinOp, ast.UnaryOp, ast.BoolOp, ast.Compare, ast.Call, ast.Subscript, ast.JoinedStr,
                ast.Attribute, ast.IfExp)


def _siguiente(nodo):
    """El primer nodo (de izquierda a derecha, de adentro hacia afuera) que ya se puede calcular."""
    for h in _hijos(nodo):
        if not _listo(h):
            encontrado = _siguiente(h)
            if encontrado is not None:
                return encontrado
            return None
    if isinstance(nodo, _CALCULABLES) and not _es_print(nodo):
        return nodo
    return None


class _Reemplazar(ast.NodeTransformer):
    def __init__(self, viejo, nuevo):
        self.viejo, self.nuevo = viejo, nuevo

    def generic_visit(self, nodo):
        for campo, valor in ast.iter_fields(nodo):
            if isinstance(valor, list):
                valor[:] = [self.nuevo if v is self.viejo else self.visit(v) if isinstance(v, ast.AST) else v
                            for v in valor]
            elif valor is self.viejo:
                setattr(nodo, campo, self.nuevo)
            elif isinstance(valor, ast.AST):
                self.visit(valor)
        return nodo


def _corto(v):
    t = repr(v)
    return t if len(t) <= 40 else t[:37] + "..."


def desglosar(stmt, linea_texto, globales, locales):
    """Lista de textos con el cálculo paso a paso, o None si no hace falta o no es seguro."""
    p = partes(stmt, linea_texto)
    if p is None:
        return None
    antes, expr, despues = p
    if not _seguro(expr):
        return None
    raiz = ast.Expression(body=copy.deepcopy(expr))
    valores = {}

    def mostrar():
        texto = ast.unparse(raiz.body)
        return antes + re.sub(r"\b__v(\d+)\b", lambda m: _corto(valores[f"__v{m.group(1)}"]), texto) + despues

    pasos = [antes + ast.unparse(expr) + despues]
    # 1) Reemplazar las variables por sus valores (todas juntas).
    cambio = False
    for nodo in list(ast.walk(raiz.body)):
        if isinstance(nodo, ast.Name) and isinstance(nodo.ctx, ast.Load):
            padre_es_funcion = any(isinstance(c, ast.Call) and c.func is nodo for c in ast.walk(raiz.body))
            if padre_es_funcion or nodo.id in ("True", "False", "None"):
                continue
            if nodo.id in locales:
                valor = locales[nodo.id]
            elif nodo.id in globales:
                valor = globales[nodo.id]
            else:
                continue
            if callable(valor) or type(valor).__name__ == "module":
                return None
            clave = f"__v{len(valores)}"
            valores[clave] = valor
            nodo.id = clave
            cambio = True
    if cambio:
        pasos.append(mostrar())
    # 2) Calcular una operación por vez.
    entorno = dict(valores)
    while len(pasos) < MAX_PASOS_LINEA:
        nodo = _siguiente(raiz.body)
        if nodo is None:
            break
        try:
            codigo = compile(ast.fix_missing_locations(ast.Expression(body=copy.deepcopy(nodo))), "<desglose>", "eval")
            valor = eval(codigo, {"__builtins__": __builtins__}, entorno)
        except Exception:
            return None
        clave = f"__v{len(valores)}"
        valores[clave] = valor
        entorno[clave] = valor
        nuevo = ast.Name(id=clave, ctx=ast.Load())
        if nodo is raiz.body:
            raiz.body = nuevo
        else:
            _Reemplazar(nodo, nuevo).visit(raiz)
        pasos.append(mostrar())
    return pasos if len(pasos) >= 3 else None
