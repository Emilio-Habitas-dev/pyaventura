"""Etapa 4 (parte 1): secciones 16 a 18 — colecciones, texto y patrones, iteradores y generadores.
Se importa desde contenido.py, que ya definió las funciones auxiliares."""
from .contenido import QI, c, desafio, escribir, hito, info, leccion, opcion, programa, proyecto, rapida

# ──────────────────────────────────────────────────────────────────────────
# SECCIÓN 16 · Colecciones pro (collections)
# ──────────────────────────────────────────────────────────────────────────
_COL = "from collections import Counter, defaultdict, deque, namedtuple\n"

E16 = [
    leccion("e16l1", "Counter: contar en un segundo", [
        info("Contar con Counter",
             "Counter (del módulo collections) recibe una lista o un texto y cuenta cuántas veces aparece "
             "cada elemento. Se usa como un diccionario.",
             c('''
             from collections import Counter
             c = Counter("banana")
             print(c)
             print(c["a"], c["z"])
             ''')),
        info("Los más comunes",
             "c.most_common(2) da los 2 elementos más repetidos como parejas (elemento, cantidad). Si hay "
             "empate, queda primero el que apareció antes. Una clave que no existe vale 0.",
             c('''
             from collections import Counter
             votos = Counter(["Ana", "Leo", "Ana", "Mia", "Leo", "Ana"])
             print(votos.most_common(2))
             ''')),
        escribir("¿Qué imprime?", "5", "s aparece 4 veces, p 2 y m 1: 4 + 2 - 1 = 5.",
                 codigo=c('''
                 from collections import Counter
                 c = Counter("mississippi")
                 print(c["s"] + c["p"] - c["m"])
                 '''), es_salida=True),
        escribir("Razona: ¿qué imprime?", ["[(3, 3), (1, 2)]", "[(3,3),(1,2)]"],
                 "El 3 aparece 3 veces y el 1 dos veces; el 2 solo una.",
                 codigo=c('''
                 from collections import Counter
                 c = Counter([3, 1, 3, 2, 3, 1])
                 print(c.most_common(2))
                 '''), razon=True, es_salida=True),
        escribir("Razona: ¿qué imprime?", "9",
                 "Quedan a: 2, b: 1 + 5 = 6 y z: 0 + 1 = 1. En total 2 + 6 + 1 = 9.",
                 codigo=c('''
                 from collections import Counter
                 c = Counter("aab")
                 c["b"] += 5
                 c["z"] += 1
                 print(sum(c.values()))
                 '''), razon=True, es_salida=True),
        programa("Pide una frase y muestra sus 3 palabras más repetidas (en minúsculas), una por línea, con "
                 "su cantidad. Si empatan, va primero la que apareció antes.\n\n"
                 "Ejemplo: «el sol y el mar y el cielo» →\nel: 3\ny: 2\nsol: 1",
                 [("el sol y el mar y el cielo", "el: 3\ny: 2\nsol: 1"), ("A a b B c", "a: 2\nb: 2\nc: 1"),
                  ("uno", "uno: 1")],
                 c('''
                 from collections import Counter
                 c = Counter(input().lower().split())
                 for palabra, n in c.most_common(3):
                     print(f"{palabra}: {n}")
                 '''), inicial="from collections import Counter\n", requiere=["Counter"]),
    ]),

    leccion("e16l2", "defaultdict: valores iniciales", [
        info("Sin KeyError",
             "defaultdict(int) crea un diccionario donde cada clave nueva empieza en 0; defaultdict(list), "
             "en una lista vacía. No hace falta revisar si la clave existe.",
             c('''
             from collections import defaultdict
             puntos = defaultdict(int)
             puntos["Ana"] += 5
             puntos["Leo"] += 2
             puntos["Ana"] += 1
             print(dict(puntos))
             ''')),
        info("Agrupar",
             "Con defaultdict(list) cada clave junta su propia lista.",
             c('''
             from collections import defaultdict
             por_letra = defaultdict(list)
             for animal in ["gato", "perro", "gallo", "pato"]:
                 por_letra[animal[0]].append(animal)
             print(dict(por_letra))
             ''')),
        escribir("¿Qué imprime?", "30", "El 3 aparece 3 veces (30) y el 5 nunca (0).",
                 codigo=c('''
                 from collections import defaultdict
                 d = defaultdict(int)
                 for x in [3, 1, 3, 3, 2]:
                     d[x] += 1
                 print(d[3] * 10 + d[5])
                 '''), es_salida=True),
        escribir("¿Qué imprime?", ["['uno', 'dos']", "['uno','dos']"],
                 "Se agrupan por largo: las de 3 letras son uno y dos.",
                 codigo=c('''
                 from collections import defaultdict
                 d = defaultdict(list)
                 for p in "uno dos tres cuatro".split():
                     d[len(p)].append(p)
                 print(d[3])
                 '''), es_salida=True),
        escribir("Razona: ¿qué imprime?", "0 0 1",
                 "Solo con LEER d[\"x\"], defaultdict crea la clave con 0: el largo pasa de 0 a 1.",
                 codigo=c('''
                 from collections import defaultdict
                 d = defaultdict(int)
                 antes = len(d)
                 valor = d["x"]
                 print(antes, valor, len(d))
                 '''), razon=True, es_salida=True),
        opcion("¿Qué pasa al ejecutar esto?",
               ["Da un error: un int no tiene append", 'd queda {"A": ["Ana"]}', 'd queda {"A": "Ana"}',
                "d queda vacío"], 0,
               "defaultdict(int) crea 0 para la clave nueva, y un número no tiene append. Hacía falta defaultdict(list).",
               codigo='from collections import defaultdict\nd = defaultdict(int)\nd["A"].append("Ana")', razon=True),
        programa("Pide n y n líneas «curso nombre». Muestra cada curso, en el orden en que apareció, con sus "
                 "estudiantes separados por coma y espacio:\n\nA: Ana, Leo\nB: Mia, Teo",
                 [("4\nA Ana\nB Mia\nA Leo\nB Teo", "A: Ana, Leo\nB: Mia, Teo"), ("1\nC Sol", "C: Sol"),
                  ("3\nB x\nA y\nB z", "B: x, z\nA: y")],
                 c('''
                 from collections import defaultdict
                 cursos = defaultdict(list)
                 for _ in range(int(input())):
                     curso, nombre = input().split()
                     cursos[curso].append(nombre)
                 for curso, nombres in cursos.items():
                     print(f"{curso}: {', '.join(nombres)}")
                 '''), inicial="from collections import defaultdict\n", requiere=["defaultdict"]),
    ]),

    leccion("e16l3", "deque: colas rápidas", [
        info("Una fila de dos puntas",
             "deque es una lista optimizada para agregar y sacar por los DOS extremos: append y appendleft "
             "agregan; pop y popleft sacan.",
             c('''
             from collections import deque
             fila = deque(["Ana", "Leo"])
             fila.append("Mia")
             fila.appendleft("Teo")
             print(fila.popleft(), fila.pop())
             print(list(fila))
             ''')),
        info("Colas y rotaciones",
             "En una COLA sale primero el que llegó primero: append para entrar y popleft para salir. "
             "rotate(1) mueve el último al principio; rotate(-1), el primero al final.",
             c('''
             from collections import deque
             d = deque([1, 2, 3, 4])
             d.rotate(1)
             print(list(d))
             d.rotate(-2)
             print(list(d))
             ''')),
        escribir("¿Qué imprime?", ["[3, 1, 2]", "[3,1,2]"], "pop saca el 3 del final y appendleft lo pone adelante.",
                 codigo=c('''
                 from collections import deque
                 d = deque([1, 2, 3])
                 d.appendleft(d.pop())
                 print(list(d))
                 '''), es_salida=True),
        escribir("Razona: ¿qué imprime?", "dc",
                 "rotate(2) deja d, e, a, b, c: el primero es d y el último c.",
                 codigo=c('''
                 from collections import deque
                 d = deque("abcde")
                 d.rotate(2)
                 print(d[0] + d[-1])
                 '''), razon=True, es_salida=True),
        escribir("Razona: ¿qué imprime?", "5",
                 "Se atienden 5, 3 y 8; el 5 vuelve como 1 y el 8 como 4. Después se atienden el 1 y el 4: 5 en total.",
                 codigo=c('''
                 from collections import deque
                 cola = deque([5, 3, 8])
                 atendidos = 0
                 while cola:
                     x = cola.popleft()
                     if x > 4:
                         cola.append(x - 4)
                     atendidos += 1
                 print(atendidos)
                 '''), razon=True, es_salida=True),
        programa("Papa caliente: pide nombres en una línea y un número k. En cada ronda la papa pasa k veces "
                 "(k veces el primero va al final de la fila) y después sale el que quedó adelante. Muestra "
                 "quién sale en cada ronda y al final quién gana:\n\nSale: Leo\nSale: Teo\nSale: Mia\nGana: Ana\n\n"
                 "(para «Ana Leo Mia Teo» y k = 1)",
                 [("Ana Leo Mia Teo\n1", "Sale: Leo\nSale: Teo\nSale: Mia\nGana: Ana"),
                  ("A B C\n2", "Sale: C\nSale: A\nGana: B"), ("Solo\n3", "Gana: Solo")],
                 c('''
                 from collections import deque
                 fila = deque(input().split())
                 k = int(input())
                 while len(fila) > 1:
                     fila.rotate(-k)
                     print(f"Sale: {fila.popleft()}")
                 print(f"Gana: {fila[0]}")
                 '''), inicial="from collections import deque\n", requiere=["deque"],
                 pista="rotate(-k) hace los k pases de una vez; popleft saca al de adelante."),
    ], minutos=5),

    leccion("e16l4", "namedtuple: tuplas con nombres", [
        info("Datos con nombre",
             "namedtuple crea un tipo de tupla cuyos elementos tienen nombre: p.x en vez de p[0]. Como "
             "toda tupla, no se puede modificar.",
             c('''
             from collections import namedtuple
             Punto = namedtuple("Punto", ["x", "y"])
             p = Punto(3, 4)
             print(p.x + p.y, p[0])
             print(p)
             ''')),
        info("_replace y orden",
             "p._replace(x=10) crea una tupla NUEVA con ese dato cambiado. Las namedtuple se ordenan como "
             "tuplas: primero por el primer campo y, si empatan, por el segundo.",
             c('''
             from collections import namedtuple
             Jugador = namedtuple("Jugador", ["puntos", "nombre"])
             equipo = [Jugador(50, "Ana"), Jugador(80, "Leo"), Jugador(50, "Abi")]
             print(sorted(equipo)[0].nombre)
             ''')),
        escribir("¿Qué imprime?", "3", "Con nombres, a = 5 y b = 2 aunque se escriban al revés. x[0] es a: 5 - 2 = 3.",
                 codigo=c('''
                 from collections import namedtuple
                 P = namedtuple("P", ["a", "b"])
                 x = P(b=2, a=5)
                 print(x[0] - x.b)
                 '''), es_salida=True),
        opcion("Razona: ¿qué imprime?",
               ["Punto(x=1, y=2) Punto(x=1, y=6)", "Punto(x=1, y=6) Punto(x=1, y=6)",
                "Punto(x=6, y=2) Punto(x=1, y=2)", "Da un error"], 0,
               "_replace no cambia p: crea q con y = 1 + 5.",
               codigo=c('''
               from collections import namedtuple
               Punto = namedtuple("Punto", ["x", "y"])
               p = Punto(1, 2)
               q = p._replace(y=p.x + 5)
               print(p, q)
               '''), razon=True, es_salida=True),
        escribir("Razona: ¿qué imprime?", ["['Ana', 'Leo', 'Mia']", "['Ana','Leo','Mia']"],
                 "Se ordena por nota (7, 7, 9) y el empate de 7 se resuelve por nombre: Ana antes que Leo.",
                 codigo=c('''
                 from collections import namedtuple
                 Alumno = namedtuple("Alumno", ["nota", "nombre"])
                 l = [Alumno(7, "Leo"), Alumno(9, "Mia"), Alumno(7, "Ana")]
                 print([a.nombre for a in sorted(l)])
                 '''), razon=True, es_salida=True),
        programa("Pide n y n líneas «nombre x y» (posiciones de amigos en un mapa). Guarda cada amigo en una "
                 "namedtuple Amigo(nombre, x, y) y muestra el más cercano al origen, con distancia |x| + |y| "
                 "(si empatan, el primero):\n\nMás cerca: Leo (3)",
                 [("3\nAna 4 -2\nLeo 1 2\nMia -5 0", "Más cerca: Leo (3)"), ("2\nX 1 1\nY -2 0", "Más cerca: X (2)"),
                  ("1\nSol 0 0", "Más cerca: Sol (0)")],
                 c('''
                 from collections import namedtuple
                 Amigo = namedtuple("Amigo", ["nombre", "x", "y"])
                 amigos = []
                 for _ in range(int(input())):
                     n, x, y = input().split()
                     amigos.append(Amigo(n, int(x), int(y)))
                 cerca = min(amigos, key=lambda a: abs(a.x) + abs(a.y))
                 print(f"Más cerca: {cerca.nombre} ({abs(cerca.x) + abs(cerca.y)})")
                 '''), inicial="from collections import namedtuple\n", requiere=["namedtuple"]),
    ]),

    leccion("e16l5", "Pilas en acción", [
        info("Pilas con listas",
             "Una PILA saca primero lo último que entró. Con una lista: append apila y pop desapila. "
             "Así funcionan «deshacer» y el historial del navegador.",
             c('''
             historial = []
             for accion in ["escribir", "borrar", "pegar"]:
                 historial.append(accion)
             print("Deshacer:", historial.pop())
             print(historial)
             ''')),
        info("Paréntesis equilibrados",
             "Cada símbolo que abre se apila; cada uno que cierra debe coincidir con el de arriba de la pila. "
             "Al final la pila debe quedar vacía.",
             c('''
             pares = {")": "(", "]": "["}
             pila = []
             ok = True
             for c in "([)]":
                 if c in "([":
                     pila.append(c)
                 elif not pila or pila.pop() != pares[c]:
                     ok = False
             print(ok and not pila)
             ''')),
        escribir("Razona: ¿qué imprime?", ["[2, 1]", "[2,1]"],
                 "5 entra; 2 saca al 5 y entra; 8 entra; 1 saca al 8 y entra: quedan 2 y 1.",
                 codigo=c('''
                 p = []
                 for x in [5, 2, 8, 1]:
                     if p and p[-1] > x:
                         p.pop()
                     p.append(x)
                 print(p)
                 '''), razon=True, es_salida=True),
        opcion("¿Cuál tiene los paréntesis equilibrados?", ["(()())", "())(()", "((())", ")("], 0,
               "En «())(()» el tercer símbolo cierra sin nada abierto; «((())» deja uno abierto; «)(» empieza cerrando.",
               razon=True),
        escribir("Razona: apilas A, B y C (en ese orden), sacas uno, apilas D y sacas dos. ¿Qué letra queda arriba?",
                 "A", "Sale C; queda A B D. Salen D y B: queda A.", razon=True),
        escribir("¿Qué imprime?", "3 1", "La pila saca el último (3); la cola, el primero (1).",
                 codigo=c('''
                 from collections import deque
                 pila, cola = [1, 2, 3], deque([1, 2, 3])
                 print(pila.pop(), cola.popleft())
                 '''), es_salida=True),
        programa("Pide un texto con ( ) [ ] { } y muestra «Equilibrado» o «No equilibrado». Los demás "
                 "caracteres no cuentan.",
                 [("{[()()]}", "Equilibrado"), ("([)]", "No equilibrado"), ("((", "No equilibrado"),
                  ("a(b)c]", "No equilibrado"), ("sin nada", "Equilibrado")],
                 c('''
                 pares = {")": "(", "]": "[", "}": "{"}
                 pila = []
                 ok = True
                 for c in input():
                     if c in "([{":
                         pila.append(c)
                     elif c in pares:
                         if not pila or pila.pop() != pares[c]:
                             ok = False
                 print("Equilibrado" if ok and not pila else "No equilibrado")
                 '''), requiere=["append", "pop"]),
    ]),
]

EXAMEN_E16 = [
    escribir("¿Qué imprime?", ["[('a', 5)]", "[('a',5)]"], "La a aparece 5 veces en «abracadabra».",
             codigo='from collections import Counter\nprint(Counter("abracadabra").most_common(1))', es_salida=True),
    escribir("Razona: ¿qué imprime?", "2 [1]",
             'len(d) se calcula primero: x e y ya existen (2). Después d["x"] + d["z"] = [1] + [] = [1].',
             codigo=c('''
             from collections import defaultdict
             d = defaultdict(list)
             d["x"].append(1)
             d["y"]
             print(len(d), d["x"] + d["z"])
             '''), razon=True, es_salida=True),
    escribir("¿Qué imprime?", ["[2, 3, 4]", "[2,3,4]"], "rotate(-1) deja 2, 3, 4, 1 y pop quita el 1.",
             codigo=c('''
             from collections import deque
             q = deque([1, 2, 3, 4])
             q.rotate(-1)
             q.pop()
             print(list(q))
             '''), es_salida=True),
    escribir("Razona: apilas 1, 2 y 3. Después sacas de la pila y metes en una COLA vacía hasta vaciar la pila. "
             "¿En qué orden salen de la cola? (números separados por espacios)", ["3 2 1", "3, 2, 1"],
             "La pila entrega 3, 2, 1 y la cola los devuelve en ese mismo orden.", razon=True),
    programa("Pide palabras en una línea y muestra cuántas aparecen EXACTAMENTE una vez.",
             [("a b a c", "2"), ("x x", "0"), ("uno", "1")],
             "from collections import Counter\nc = Counter(input().split())\nprint(sum(1 for n in c.values() if n == 1))"),
    programa("Pide n y n líneas «equipo puntos» (un equipo puede repetirse). Muestra el equipo con más puntos "
             "sumados y su total (no habrá empates):\n\nRojo: 12",
             [("3\nRojo 5\nAzul 9\nRojo 7", "Rojo: 12"), ("2\nVerde 1\nAzul 4", "Azul: 4")],
             c('''
             from collections import defaultdict
             total = defaultdict(int)
             for _ in range(int(input())):
                 e, p = input().split()
                 total[e] += int(p)
             mejor = max(total, key=total.get)
             print(f"{mejor}: {total[mejor]}")
             ''')),
]

RELAMPAGO_E16 = [
    rapida(QI, "2", 'print(Counter("ojo")["o"])', 12, _COL),
    rapida(QI, "1", "print(Counter([1, 1, 2]).most_common(1)[0][0])", 20, _COL),
    rapida(QI, "3", 'd = defaultdict(int)\nd["a"] += 3\nprint(d["a"] + d["b"])', 15, _COL),
    rapida(QI, "3", "d = deque([1, 2, 3])\nd.rotate(1)\nprint(d[0])", 15, _COL),
    rapida(QI, "5", "d = deque([4, 5])\nd.appendleft(6)\nprint(d.pop())", 15, _COL),
    rapida(QI, ["[1, 2, 9]", "[1,2,9]"], "p = [1, 2, 3]\np.pop()\np.append(9)\nprint(p)", 15),
    rapida("Cola: entran A, B y C, y sale uno. ¿Quién queda adelante?", ["B"], segundos=12),
    rapida(QI, "3", 'P = namedtuple("P", ["x", "y"])\nprint(P(2, 5).y - P(2, 5).x)', 20, _COL),
    rapida(QI, "3", 'print(len(Counter("abcabc")))', 12, _COL),
    rapida(QI, "2", "d = defaultdict(list)\nd[1].append(2)\nprint(len(d[5]) + len(d))", 25, _COL),
]

_CAFE_1 = c('''
from collections import Counter, defaultdict, deque
pedidos = []
for _ in range(int(input())):
    cliente, producto = input().split()
    pedidos.append((cliente, producto))
conteo = Counter([p for c, p in pedidos])
producto, veces = conteo.most_common(1)[0]
print(f"Pedidos: {len(pedidos)}")
print(f"Más pedido: {producto} ({veces})")
''')
_CAFE_2 = _CAFE_1 + "\n" + c('''
por_cliente = defaultdict(list)
for c, p in pedidos:
    por_cliente[c].append(p)
for c, lista in por_cliente.items():
    print(f"{c}: {', '.join(lista)}")
''')
_CAFE_3 = _CAFE_2 + "\n" + c('''
cola = deque([p for c, p in pedidos])
turno = 0
while cola:
    turno += 1
    lote = [cola.popleft()]
    if cola:
        lote.append(cola.popleft())
    print(f"Turno {turno}: {', '.join(lote)}")
''')
_CAFE_IN = ["5\nAna jugo\nLeo pan\nAna pan\nMia jugo\nTeo jugo", "3\nSol agua\nSol agua\nMax pan"]
PROYECTO_E16 = proyecto(
    "La cafetería de la escuela",
    "La cafetería recibe pedidos «cliente producto» y la cocina los prepara en orden. Vas a usar Counter, "
    "defaultdict y deque para organizar el recreo más ocupado del año.",
    [
        hito("Lo más pedido",
             "Pide n y n líneas «cliente producto». Muestra cuántos pedidos hubo y el producto más pedido "
             "(si empatan, el que apareció antes):\n\nPedidos: 5\nMás pedido: jugo (3)",
             [(_CAFE_IN[0], "Pedidos: 5\nMás pedido: jugo (3)"), (_CAFE_IN[1], "Pedidos: 3\nMás pedido: agua (2)")],
             _CAFE_1, requiere=["Counter"]),
        hito("Pedidos por cliente",
             "Agrega cada cliente (en orden de aparición) con sus productos:\n\n...\nAna: jugo, pan\nLeo: pan\n"
             "Mia: jugo\nTeo: jugo",
             [(_CAFE_IN[0], "Pedidos: 5\nMás pedido: jugo (3)\nAna: jugo, pan\nLeo: pan\nMia: jugo\nTeo: jugo"),
              (_CAFE_IN[1], "Pedidos: 3\nMás pedido: agua (2)\nSol: agua, agua\nMax: pan")],
             _CAFE_2, requiere=["defaultdict"]),
        hito("La cocina por turnos",
             "La cocina prepara 2 pedidos por turno, en el orden de llegada. Usa una deque y muestra cada turno:"
             "\n\n...\nTurno 1: jugo, pan\nTurno 2: pan, jugo\nTurno 3: jugo",
             [(_CAFE_IN[0], "Pedidos: 5\nMás pedido: jugo (3)\nAna: jugo, pan\nLeo: pan\nMia: jugo\nTeo: jugo\n"
                            "Turno 1: jugo, pan\nTurno 2: pan, jugo\nTurno 3: jugo"),
              (_CAFE_IN[1], "Pedidos: 3\nMás pedido: agua (2)\nSol: agua, agua\nMax: pan\n"
                            "Turno 1: agua, agua\nTurno 2: pan")],
             _CAFE_3, requiere=["popleft"]),
    ])

# ──────────────────────────────────────────────────────────────────────────
# SECCIÓN 17 · Texto y patrones (métodos de str, formato y re)
# ──────────────────────────────────────────────────────────────────────────
E17 = [
    leccion("e17l1", "Buscar dentro de textos", [
        info("find y count",
             "t.find(x) da la posición donde empieza x, o -1 si no está. t.count(x) cuenta cuántas veces "
             "aparece, sin superponer apariciones.",
             'print("banana".find("na"), "banana".find("x"), "banana".count("a"))'),
        info("Empieza, termina y desde dónde",
             "startswith y endswith revisan el comienzo y el final. find acepta un segundo número: la "
             "posición desde donde buscar.",
             'archivo = "foto.png"\nprint(archivo.endswith(".png"), archivo.startswith("Foto"))\nprint("banana".find("a", 2))'),
        escribir("Razona: ¿qué imprime?", "1",
                 "Encuentra «ana» en 0 y sigue buscando desde el 3 («nas»): no hay otra sin superponer.",
                 codigo='print("ananas".count("ana"))', razon=True, es_salida=True),
        escribir("¿Qué imprime?", "5", "Desde la posición 1, la siguiente t está en «tristes», en la posición 5.",
                 codigo='t = "tres tristes tigres"\nprint(t.find("t", 1))', es_salida=True),
        escribir("Razona: ¿qué imprime?", "b", "i = 1 (primer guion) y j = 3 (el siguiente). t[2:3] es «b».",
                 codigo='t = "a-b-c-d"\ni = t.find("-")\nj = t.find("-", i + 1)\nprint(t[i + 1:j])',
                 razon=True, es_salida=True),
        opcion("Con t = \"informe_final.pdf\", ¿cuál de estas expresiones es True?",
               ['t.find("final") > 0', 't.find("informe") > 0', 't.startswith(".pdf")', 't.count("_") == 2'], 0,
               "«final» empieza en la posición 8. «informe» está en la 0, que no es > 0. Solo hay un guion bajo.",
               opciones_codigo=True, razon=True),
        programa("Pide un texto y una palabra. Muestra todas las posiciones donde empieza la palabra, separadas "
                 "por espacios (pueden superponerse), o «No está». Usa find con posición de inicio.\n\n"
                 "Ejemplo: banana y ana → 1 3",
                 [("banana\nana", "1 3"), ("hola\nx", "No está"), ("aaaa\naa", "0 1 2")],
                 c('''
                 t = input()
                 p = input()
                 pos = []
                 i = t.find(p)
                 while i != -1:
                     pos.append(str(i))
                     i = t.find(p, i + 1)
                 print(" ".join(pos) if pos else "No está")
                 '''), requiere=["find", "while"]),
    ]),

    leccion("e17l2", "Revisar y transformar textos", [
        info("¿Qué tiene el texto?",
             "isdigit() es True si todos son dígitos; isalpha(), si todos son letras; isalnum(), si son "
             "letras o dígitos. Un espacio hace que isalpha dé False.",
             'print("2026".isdigit(), "12a".isdigit(), "Hola".isalpha(), "Hola mundo".isalpha())'),
        info("Transformar",
             "title() pone mayúscula al inicio de cada palabra, swapcase() invierte mayúsculas y minúsculas y "
             "zfill(n) rellena con ceros a la izquierda hasta n caracteres.",
             'print("ana maría".title())\nprint("PyThOn".swapcase())\nprint("42".zfill(5))'),
        escribir("¿Qué imprime?", "007-abc", "zfill(3) da «007»; upper y luego swapcase vuelven a minúsculas.",
                 codigo='print("7".zfill(3) + "-" + "abc".upper().swapcase())', es_salida=True),
        escribir("Razona: ¿qué imprime?", "14", "Suma solo los dígitos: 1 + 2 + 2 + 3 + 3 + 3 = 14.",
                 codigo='c = 0\nfor ch in "a1b22c333":\n    if ch.isdigit():\n        c += int(ch)\nprint(c)',
                 razon=True, es_salida=True),
        opcion("Razona: ¿qué imprime?", ["False False", "True False", "True True", "False True"], 0,
               "El signo - y el punto no son dígitos.",
               codigo='print("-5".isdigit(), "3.5".isdigit())', razon=True, es_salida=True),
        programa("Valida un nombre de usuario. Reglas, en este orden:\n"
                 "1) entre 4 y 10 caracteres → si no: Largo inválido\n"
                 "2) empieza con letra → si no: Debe empezar con letra\n"
                 "3) solo letras y números → si no: Solo letras y números\n"
                 "Si cumple todo: Válido",
                 [("ana2026", "Válido"), ("ab", "Largo inválido"), ("1abc", "Debe empezar con letra"),
                  ("ana_12", "Solo letras y números"), ("abcdefghijk", "Largo inválido")],
                 c('''
                 u = input()
                 if not 4 <= len(u) <= 10:
                     print("Largo inválido")
                 elif not u[0].isalpha():
                     print("Debe empezar con letra")
                 elif not u.isalnum():
                     print("Solo letras y números")
                 else:
                     print("Válido")
                 '''), pista="isalnum() revisa letras y números a la vez."),
    ]),

    leccion("e17l3", "Formato profesional", [
        info("Alinear y rellenar",
             "En una f-string, después de : va el formato. {x:>8} alinea a la derecha en 8 espacios, {x:<8} "
             "a la izquierda y {x:^8} al centro. {x:*^8} rellena con *.",
             c('''
             for n, p in [("pan", 2), ("leche", 15)]:
                 print(f"{n:<8}{p:>4}")
             print(f"{'FIN':*^12}")
             ''')),
        info("Decimales, miles y porcentajes",
             "{x:.2f} muestra 2 decimales, {x:,} separa miles con coma y {x:.1%} muestra un porcentaje.",
             'print(f"{3.14159:.2f}")\nprint(f"{1234567:,}")\nprint(f"{0.256:.1%}")'),
        escribir("¿Qué imprime?", "007|2.50", ":03d rellena con ceros y :.2f deja dos decimales.",
                 codigo='print(f"{7:03d}|{2.5:.2f}")', es_salida=True),
        escribir("Razona: ¿qué imprime?", "14",
                 "«ab» se rellena hasta 6. «abcdefgh» ya mide 8: el formato no recorta. 6 + 8 = 14.",
                 codigo='print(len(f"{\'ab\':>6}") + len(f"{\'abcdefgh\':>6}"))', razon=True, es_salida=True),
        escribir("¿Qué imprime?", "--x--", "Centrado en 5 caracteres, rellenando con guiones.",
                 codigo='print(f"{\'x\':-^5}")', es_salida=True),
        opcion("¿Qué imprime?", ["67%", "66%", "0.67%", "66.7%"], 0, "2/3 = 0.666..., como porcentaje sin decimales redondea a 67 %.",
               codigo='print(f"{2/3:.0%}")', es_salida=True),
        programa("Pide n y n líneas «producto precio» (el precio puede tener decimales). Muestra un recibo: cada "
                 "producto alineado a la izquierda en 10 espacios y su precio a la derecha en 8, con 2 decimales. "
                 "Al final, la línea Total con el mismo formato.",
                 [("2\npan 1.5\nleche 12", f"{'pan':<10}{1.5:>8.2f}\n{'leche':<10}{12:>8.2f}\n{'Total':<10}{13.5:>8.2f}"),
                  ("1\nchicle 0.25", f"{'chicle':<10}{0.25:>8.2f}\n{'Total':<10}{0.25:>8.2f}")],
                 c('''
                 total = 0
                 for _ in range(int(input())):
                     producto, precio = input().split()
                     precio = float(precio)
                     total += precio
                     print(f"{producto:<10}{precio:>8.2f}")
                 print(f"{'Total':<10}{total:>8.2f}")
                 '''), pista='f"{producto:<10}{precio:>8.2f}"'),
    ]),

    leccion("e17l4", "Expresiones regulares: buscar patrones", [
        info("Patrones con re",
             "El módulo re busca PATRONES en textos. \\d significa «un dígito» y + «uno o más». "
             "re.findall(patrón, texto) da la lista de todo lo que coincide. La r antes de las comillas evita "
             "que Python cambie las barras \\.",
             c(r'''
             import re
             print(re.findall(r"\d+", "Tengo 12 años y 3 perros"))
             ''')),
        info("Clases de caracteres",
             "[aeiou] coincide con UNA vocal; [a-z], con una minúscula; [A-Z], con una mayúscula; \\w, con "
             "letra, dígito o _; \\s, con un espacio. * es «cero o más» y {3}, «exactamente 3».",
             c(r'''
             import re
             print(re.findall(r"[aeiou]", "murcielago"))
             print(re.findall(r"\d{3}", "12345678"))
             ''')),
        escribir("¿Qué imprime?", ["['1', '2', '2']", "['1','2','2']"], "Sin +, cada dígito es una coincidencia aparte.",
                 codigo=c(r'''
                 import re
                 print(re.findall(r"\d", "a1b22"))
                 '''), es_salida=True),
        escribir("Razona: ¿qué imprime?", "3", "Los grupos de dígitos son 10, 200 y 210.",
                 codigo=c(r'''
                 import re
                 print(len(re.findall(r"\d+", "10 + 200 = 210")))
                 '''), razon=True, es_salida=True),
        escribir("Razona: ¿qué imprime?", ["['Ana', 'Leo', 'Lima']", "['Ana','Leo','Lima']"],
                 "Una mayúscula seguida de cero o más letras: las palabras que empiezan con mayúscula.",
                 codigo=c(r'''
                 import re
                 print(re.findall(r"[A-Z]\w*", "Ana y Leo viven en Lima"))
                 '''), razon=True, es_salida=True),
        opcion("¿Qué patrón encuentra los números de exactamente 4 cifras en «Año 2026, código 77, sala 1234»?",
               [r'r"\d{4}"', r'r"\d+"', r'r"[0-9]"', r'r"\w{4}"'], 0,
               r"\d+ también toma el 77; [0-9] toma dígitos sueltos; \w{4} también toma letras («códi»).",
               opciones_codigo=True, razon=True),
        programa("Pide un texto y muestra la SUMA de todos los números enteros que aparecen en él. Usa re.findall.\n\n"
                 "Ejemplo: «Compré 3 panes y 12 huevos» → 15",
                 [("Compré 3 panes y 12 huevos", "15"), ("sin números", "0"), ("a1b2c300", "303")],
                 c(r'''
                 import re
                 print(sum([int(n) for n in re.findall(r"\d+", input())]))
                 '''), inicial="import re\n", requiere=["findall"]),
    ], minutos=5),

    leccion("e17l5", "Expresiones regulares: validar y reemplazar", [
        info("¿Coincide todo el texto?",
             "re.fullmatch(patrón, texto) coincide solo si TODO el texto cumple el patrón (si no, da None). "
             "? significa «opcional».",
             c(r'''
             import re
             print(bool(re.fullmatch(r"\d{4}", "2026")), bool(re.fullmatch(r"\d{4}", "20265")))
             print(bool(re.fullmatch(r"colou?r", "color")))
             ''')),
        info("Reemplazar con re.sub",
             "re.sub(patrón, nuevo, texto) cambia cada coincidencia. Sirve para limpiar datos u ocultar información.",
             c(r'''
             import re
             print(re.sub(r"\d", "*", "Clave: 4521"))
             print(re.sub(r"\s+", " ", "mucho     espacio   aquí"))
             ''')),
        escribir("¿Qué imprime?", "True False",
                 "El patrón pide letras y DESPUÉS dígitos opcionales; «123abc» empieza con dígitos.",
                 codigo=c(r'''
                 import re
                 p = r"[a-z]+\d*"
                 print(bool(re.fullmatch(p, "abc123")), bool(re.fullmatch(p, "123abc")))
                 '''), es_salida=True),
        escribir("Razona: ¿qué imprime?", "prgrmr", "Se reemplaza cada vocal por nada.",
                 codigo=c(r'''
                 import re
                 print(re.sub(r"[aeiou]", "", "programar"))
                 '''), razon=True, es_salida=True),
        opcion("Con re.fullmatch, ¿qué patrón acepta patentes como ABC-123 (3 mayúsculas, guion, 3 dígitos) y "
               "rechaza todo lo demás?",
               [r'r"[A-Z]{3}-\d{3}"', r'r"[A-Z]+-\d+"', r'r"\w{3}-\w{3}"', r'r"[A-Z]{3}\d{3}"'], 0,
               r"[A-Z]+-\d+ también acepta ABCD-12345; \w{3} acepta minúsculas y dígitos; [A-Z]{3}\d{3} olvida el guion.",
               opciones_codigo=True, razon=True),
        escribir("¿Qué imprime?", "3", "re.sub quita todos los espacios y queda «abc».",
                 codigo=c(r'''
                 import re
                 print(len(re.sub(r"\s", "", "a b  c")))
                 '''), es_salida=True),
        programa("Pide un correo y muestra «Correo válido» o «Correo inválido». Es válido si tiene: letras, "
                 "números, puntos o guiones bajos; una @; un dominio en minúsculas; un punto; y de 2 a 3 "
                 "minúsculas al final. {2,3} significa «de 2 a 3 veces».",
                 [("ana.lopez@mail.com", "Correo válido"), ("leo_2@escuela.cl", "Correo válido"),
                  ("sin_arroba.com", "Correo inválido"), ("mia@mail.comm", "Correo inválido"),
                  ("a@b.c", "Correo inválido")],
                 c(r'''
                 import re
                 correo = input()
                 if re.fullmatch(r"[\w.]+@[a-z]+\.[a-z]{2,3}", correo):
                     print("Correo válido")
                 else:
                     print("Correo inválido")
                 '''), inicial="import re\n", requiere=["fullmatch"],
                 pista=r'Patrón: r"[\w.]+@[a-z]+\.[a-z]{2,3}" (\. es un punto de verdad).'),
    ], minutos=5),
]

EXAMEN_E17 = [
    escribir("¿Qué imprime?", "3", 'La primera c está en 2 y la siguiente desde 3, en 5: 5 - 2 = 3.',
             codigo='print("abcabc".find("c", 3) - "abcabc".find("c"))', es_salida=True),
    escribir("¿Qué imprime?", "  ok|3.142", "«ok» se alinea a la derecha en 4 espacios y pi queda con 3 decimales.",
             codigo='print(f"{\'ok\':>4}|{3.14159:.3f}")', es_salida=True),
    escribir("Razona: ¿qué imprime?", ["['2', '10', '3']", "['2','10','3']"], "Los puntos separan tres grupos de dígitos.",
             codigo=c(r'''
             import re
             print(re.findall(r"\d+", "v2.10.3"))
             '''), razon=True, es_salida=True),
    escribir("¿Qué imprime?", "# y # y #", "Cada grupo de dígitos se reemplaza por un solo #.",
             codigo=c(r'''
             import re
             print(re.sub(r"\d+", "#", "12 y 345 y 6"))
             '''), es_salida=True),
    programa("Pide una frase y muestra cuántas palabras empiezan con mayúscula.",
             [("Ana y Leo van a Lima", "3"), ("todo minúscula", "0")],
             "print(sum(1 for p in input().split() if p[0].isupper()))"),
    programa("Pide una fecha y muestra «Formato correcto» si tiene la forma dd/mm/aaaa (2 dígitos, /, 2 dígitos, "
             "/, 4 dígitos) o «Formato incorrecto». Usa re.fullmatch.",
             [("17/10/2026", "Formato correcto"), ("1/10/2026", "Formato incorrecto"),
              ("17-10-2026", "Formato incorrecto")],
             c(r'''
             import re
             if re.fullmatch(r"\d{2}/\d{2}/\d{4}", input()):
                 print("Formato correcto")
             else:
                 print("Formato incorrecto")
             '''), requiere=["fullmatch"]),
]

_RE = "import re\n"
RELAMPAGO_E17 = [
    rapida(QI, "2", 'print("hola".find("l"))', 12),
    rapida(QI, "4", 'print("ojo ojo".count("o"))', 12),
    rapida(QI, "00abc", 'print("abc".zfill(5))', 15),
    rapida(QI, "False", 'print("12".isdigit() and "1 2".isdigit())', 15),
    rapida(QI, "2", 'print(f"{5:>3}".count(" "))', 20),
    rapida(QI, "25%", 'print(f"{1/4:.0%}")', 15),
    rapida(QI, "3", 'print(len(re.findall(r"\\d", "a1b2c3")))', 15, _RE),
    rapida(QI, "coso", 'print(re.sub(r"a", "o", "casa"))', 15, _RE),
    rapida(QI, "False", 'print(bool(re.fullmatch(r"\\d+", "12a")))', 15, _RE),
    rapida(QI, "1", 'print("mar del plata".title().count("D"))', 20),
]

_MSJ_1 = c(r'''
import re
texto = input()
etiquetas = re.findall(r"#\w+", texto)
if etiquetas:
    print("Hashtags: " + ", ".join(etiquetas))
else:
    print("Hashtags: ninguno")
''')
_MSJ_2 = _MSJ_1 + "\n" + c(r'''
menciones = re.findall(r"@\w+", texto)
print(f"Menciones: {len(menciones)}")
''')
_MSJ_3 = _MSJ_2 + "\n" + c(r'''
print("Mensaje: " + re.sub(r"\d{6,}", "[oculto]", texto))
''')
_MSJ_IN = ["Hola @ana y @leo, la #feria es el viernes. Llamen al 5551234 #python", "sin nada 123"]
PROYECTO_E17 = proyecto(
    "El analizador de mensajes",
    "El diario escolar publica mensajes de los estudiantes. Antes de publicarlos, tu programa encuentra los "
    "hashtags, cuenta las menciones y oculta los números de teléfono. Todo con expresiones regulares.",
    [
        hito("Hashtags",
             "Pide un mensaje y muestra sus hashtags (# seguido de letras o números) separados por coma y "
             "espacio, o «ninguno»:\n\nHashtags: #feria, #python",
             [(_MSJ_IN[0], "Hashtags: #feria, #python"), (_MSJ_IN[1], "Hashtags: ninguno")],
             _MSJ_1, requiere=["findall"]),
        hito("Menciones",
             "Agrega cuántas menciones (@ seguido de letras o números) tiene:\n\n...\nMenciones: 2",
             [(_MSJ_IN[0], "Hashtags: #feria, #python\nMenciones: 2"), (_MSJ_IN[1], "Hashtags: ninguno\nMenciones: 0")],
             _MSJ_2),
        hito("Ocultar teléfonos",
             "Muestra el mensaje con cada número de 6 o más dígitos reemplazado por [oculto]. \\d{6,} significa "
             "«6 o más dígitos».\n\n...\nMensaje: Hola @ana y @leo, la #feria es el viernes. Llamen al [oculto] #python",
             [(_MSJ_IN[0], "Hashtags: #feria, #python\nMenciones: 2\nMensaje: Hola @ana y @leo, la #feria es el "
                           "viernes. Llamen al [oculto] #python"),
              (_MSJ_IN[1], "Hashtags: ninguno\nMenciones: 0\nMensaje: sin nada 123")],
             _MSJ_3, requiere=["sub"]),
    ])

# ──────────────────────────────────────────────────────────────────────────
# SECCIÓN 18 · Iteradores y generadores
# ──────────────────────────────────────────────────────────────────────────
_IT = "from itertools import accumulate, combinations, permutations, product\n"

E18 = [
    leccion("e18l1", "iter y next", [
        info("Recorrer paso a paso",
             "iter(lista) crea un ITERADOR: un objeto que entrega los elementos de a uno. next(it) da el "
             "siguiente. Cuando no quedan, next lanza StopIteration.",
             c('''
             it = iter(["a", "b", "c"])
             print(next(it))
             print(next(it))
             for resto in it:
                 print("for:", resto)
             ''')),
        info("Un iterador se gasta",
             "Un iterador recuerda por dónde va y no vuelve atrás. next(it, valor) devuelve valor en vez de "
             "lanzar un error cuando se acaba.",
             'it = iter([1, 2])\nprint(sum(it), sum(it))\nprint(next(it, "fin"))'),
        escribir("¿Qué imprime?", "50", "El primer next saca el 10; después 20 + 30.",
                 codigo="it = iter([10, 20, 30, 40])\nnext(it)\nprint(next(it) + next(it))", es_salida=True),
        escribir("Razona: ¿qué imprime?", ["['h', 'o', 'l', 'a'] []", "['h','o','l','a'] []"],
                 "El primer list gasta el iterador; el segundo ya no recibe nada.",
                 codigo='it = iter("hola")\nprint(list(it), list(it))', razon=True, es_salida=True),
        escribir("Razona: ¿qué imprime?", "12",
                 "Cuando x es 2, next(it) se salta el 3. Se suman 1, 2, 4 y 5.",
                 codigo="it = iter([1, 2, 3, 4, 5])\ntotal = 0\nfor x in it:\n    if x == 2:\n        next(it)\n    total += x\nprint(total)",
                 razon=True, es_salida=True),
        opcion("Razona: ¿qué imprime?",
               ["[(1, 2), (3, 4), (5, 6)]", "[(1, 1), (2, 2), (3, 3), (4, 4), (5, 5), (6, 6)]",
                "[(1, 2), (2, 3), (3, 4), (4, 5), (5, 6)]", "[]"], 0,
               "zip pide un elemento a cada argumento, pero los dos son el MISMO iterador: toma de a dos.",
               codigo="it = iter([1, 2, 3, 4, 5, 6])\nprint(list(zip(it, it)))", razon=True, es_salida=True),
        programa("Pide números en una línea. El PRIMERO dice cuántos de los siguientes hay que sumar. Muestra esa "
                 "suma (el resto se ignora). Usa un iterador con next.\n\nEjemplo: 3 5 1 2 100 → 8",
                 [("3 5 1 2 100", "8"), ("0 9 9", "0"), ("2 4 6", "10")],
                 c('''
                 it = iter([int(x) for x in input().split()])
                 k = next(it)
                 total = 0
                 for _ in range(k):
                     total += next(it)
                 print(total)
                 '''), requiere=["next"]),
    ]),

    leccion("e18l2", "Generadores con yield", [
        info("Funciones que entregan de a poco",
             "Una función con yield es un GENERADOR: cada yield entrega un valor y la función queda en pausa "
             "hasta que se pide el siguiente.",
             c('''
             def cuenta_atras(n):
                 while n > 0:
                     yield n
                     n -= 1

             print(list(cuenta_atras(3)))
             for x in cuenta_atras(2):
                 print(x)
             ''')),
        info("Pausa y continúa",
             "El código entre un yield y el siguiente solo se ejecuta cuando se pide otro valor. Un generador no "
             "guarda todos los valores: los calcula a medida que se piden.",
             c('''
             def g():
                 print("A")
                 yield 1
                 print("B")
                 yield 2

             it = g()
             print(next(it))
             ''')),
        escribir("¿Qué imprime?", ["[0, 4, 16, 36]", "[0,4,16,36]"], "Los pares 0, 2, 4 y 6, al cuadrado.",
                 codigo="def pares(n):\n    for i in range(n):\n        if i % 2 == 0:\n            yield i * i\n\nprint(list(pares(7)))",
                 es_salida=True),
        escribir("Razona: ¿qué letras se imprimen? (escríbelas juntas)", ["AB", "A B"],
                 "Cada next avanza hasta el siguiente yield: el primero imprime A, el segundo B. C nunca llega.",
                 codigo='def g():\n    print("A")\n    yield 1\n    print("B")\n    yield 2\n    print("C")\n\nit = g()\nnext(it)\nnext(it)',
                 razon=True),
        escribir("¿Qué imprime?", ["[0, 1, 1, 2, 3, 5, 8]", "[0,1,1,2,3,5,8]"],
                 "El generador no termina nunca, pero solo se le piden 7 valores.",
                 codigo="def fib():\n    a, b = 0, 1\n    while True:\n        yield a\n        a, b = b, a + b\n\nit = fib()\nprint([next(it) for _ in range(7)])",
                 es_salida=True),
        escribir("Razona: ¿qué imprime?", ["[1]", "[ 1 ]"], "return termina el generador: el segundo yield nunca se alcanza.",
                 codigo="def g():\n    yield 1\n    return\n    yield 2\n\nprint(list(g()))", razon=True, es_salida=True),
        programa("Crea un generador digitos(n) que entregue los dígitos de n de DERECHA a izquierda (usa % 10 y "
                 "// 10). Pide n (mayor que 0) y muestra la lista de dígitos y su suma:\n\n[4, 3, 2, 1]\nSuma: 10",
                 [("1234", "[4, 3, 2, 1]\nSuma: 10"), ("7", "[7]\nSuma: 7"), ("1050", "[0, 5, 0, 1]\nSuma: 6")],
                 c('''
                 def digitos(n):
                     while n > 0:
                         yield n % 10
                         n //= 10

                 n = int(input())
                 print(list(digitos(n)))
                 print(f"Suma: {sum(digitos(n))}")
                 '''), requiere=["yield"]),
    ]),

    leccion("e18l3", "Generadores sin fin y expresiones generadoras", [
        info("Expresiones generadoras",
             "(x * x for x in datos) se parece a una comprensión, pero con paréntesis: no crea la lista, entrega "
             "los valores de a uno. sum(), max() y any() la reciben directamente.",
             'datos = [3, 1, 4]\nprint(sum(x * x for x in datos))\ng = (x * 2 for x in datos)\nprint(next(g), list(g))'),
        info("Sin fin",
             "Un generador con while True no cuelga el programa: solo calcula lo que se pide. Se corta con break "
             "o con un contador.",
             c('''
             def naturales():
                 n = 1
                 while True:
                     yield n
                     n += 1

             for n in naturales():
                 if n * n > 50:
                     print(n)
                     break
             ''')),
        escribir("¿Qué imprime?", "18", "Múltiplos de 3 menores que 10: 0 + 3 + 6 + 9.",
                 codigo="print(sum(x for x in range(10) if x % 3 == 0))", es_salida=True),
        escribir("Razona: ¿qué imprime?", "4 0", "max recorre todo el generador; a sum ya no le queda nada.",
                 codigo='g = (len(p) for p in ["sol", "luna", "mar"])\nprint(max(g), sum(g))', razon=True, es_salida=True),
        escribir("Razona: ¿qué imprime?", "128", "Las potencias de 2 son 1, 2, 4, ..., 64, 128: la primera mayor que 100.",
                 codigo="def potencias():\n    p = 1\n    while True:\n        yield p\n        p *= 2\n\nfor x in potencias():\n    if x > 100:\n        print(x)\n        break",
                 razon=True, es_salida=True),
        escribir("Razona: ¿qué imprime?", "True [3]", "in consume el generador hasta encontrar el 2; solo queda el 3.",
                 codigo="g = (x for x in [1, 2, 3])\nprint(2 in g, list(g))", razon=True, es_salida=True),
        programa("Crea un generador INFINITO primos() que entregue 2, 3, 5, 7, 11... Pide n y muestra los primeros "
                 "n primos separados por espacios.\n\nEjemplo: 5 → 2 3 5 7 11",
                 [("5", "2 3 5 7 11"), ("1", "2"), ("10", "2 3 5 7 11 13 17 19 23 29")],
                 c('''
                 def primos():
                     n = 2
                     while True:
                         if all(n % d != 0 for d in range(2, int(n ** 0.5) + 1)):
                             yield n
                         n += 1

                 it = primos()
                 print(" ".join(str(next(it)) for _ in range(int(input()))))
                 '''), requiere=["yield"],
                 pista="Un número n es primo si ningún d entre 2 y la raíz de n lo divide."),
    ], minutos=5),

    leccion("e18l4", "any, all, enumerate y zip", [
        info("any y all",
             "any(...) es True si AL MENOS UNO es verdadero; all(...), si TODOS lo son. Se detienen apenas "
             "conocen la respuesta.",
             "notas = [7, 9, 4]\nprint(any(n < 6 for n in notas), all(n >= 4 for n in notas))"),
        info("Numerar y emparejar",
             "enumerate(lista, 1) numera desde 1. zip se detiene en la lista más corta, y zip(*tabla) da las "
             "COLUMNAS de una tabla.",
             'tabla = [[1, 2, 3], [4, 5, 6]]\nprint(list(zip(*tabla)))\nfor i, x in enumerate("ab", 1):\n    print(i, x)'),
        escribir("Razona: ¿qué imprime?", "True False",
                 "all de nada es True (nadie lo contradice); any de nada es False (nadie lo cumple).",
                 codigo="print(all([]), any([]))", razon=True, es_salida=True),
        escribir("¿Qué imprime?", ["[2, 4, 6]", "[2,4,6]"], "Contando desde 1, las a de «banana» están en 2, 4 y 6.",
                 codigo='print([i for i, c in enumerate("banana", 1) if c == "a"])', es_salida=True),
        escribir("Razona: ¿qué imprime?", ["[9, 12]", "[9,12]"], "zip(*m) da las columnas (1, 3, 5) y (2, 4, 6).",
                 codigo="m = [[1, 2], [3, 4], [5, 6]]\nprint([sum(col) for col in zip(*m)])", razon=True, es_salida=True),
        escribir("¿Qué imprime?", "True", "any encuentra el 9; all falla con -1, y not lo convierte en True.",
                 codigo="print(any(x > 5 for x in [1, 9, 2]) and not all(x > 0 for x in [1, -1]))", es_salida=True),
        programa("Pide dos líneas: las respuestas correctas de una prueba y las de un estudiante (letras separadas "
                 "por espacios). Muestra los números de las preguntas (desde 1) que respondió mal, separados por "
                 "espacios, o «Perfecto». Usa zip y enumerate.",
                 [("a b c d\na c c b", "2 4"), ("a b\na b", "Perfecto"), ("a\nb", "1")],
                 c('''
                 correctas = input().split()
                 dadas = input().split()
                 mal = [str(i) for i, (a, b) in enumerate(zip(correctas, dadas), 1) if a != b]
                 print(" ".join(mal) if mal else "Perfecto")
                 '''), requiere=["zip", "enumerate"]),
    ]),

    leccion("e18l5", "itertools: combinar sin bucles", [
        info("Combinaciones y permutaciones",
             "El módulo itertools genera combinaciones: combinations(datos, 2) da los grupos de 2 sin importar "
             "el orden; permutations(datos, 2), todas las parejas ordenadas.",
             'from itertools import combinations, permutations\nprint(list(combinations("ABC", 2)))\n'
             'print(len(list(permutations("ABC", 2))))'),
        info("product y accumulate",
             "product(a, b) combina cada elemento de a con cada uno de b, como dos for anidados. "
             "accumulate(datos) da las sumas acumuladas.",
             'from itertools import accumulate, product\nprint(list(product([1, 2], "xy")))\nprint(list(accumulate([3, 1, 4])))'),
        escribir("Razona: ¿qué imprime?", "10", "Grupos de 2 entre 5 elementos: 5 × 4 / 2 = 10.",
                 codigo="from itertools import combinations\nprint(len(list(combinations(range(5), 2))))",
                 razon=True, es_salida=True),
        escribir("Razona: ¿qué imprime?", "24", "Para el primer lugar hay 4 opciones, para el segundo 3 y para el tercero 2.",
                 codigo='from itertools import permutations\nprint(len(list(permutations("ABCD", 3))))',
                 razon=True, es_salida=True),
        escribir("¿Qué imprime?", ["[5, 3, 6]", "[5,3,6]"], "5, después 5 - 2 = 3 y después 3 + 3 = 6.",
                 codigo="from itertools import accumulate\nprint(list(accumulate([5, -2, 3])))", es_salida=True),
        escribir("Razona: ¿qué imprime?", "6", "Las parejas de dados que suman 7: (1,6), (2,5), (3,4), (4,3), (5,2) y (6,1).",
                 codigo="from itertools import product\nprint(sum(1 for a, b in product(range(1, 7), range(1, 7)) if a + b == 7))",
                 razon=True, es_salida=True),
        programa("Pide números en una línea y un objetivo. Muestra cuántos GRUPOS DE 3 números (de posiciones "
                 "distintas) suman el objetivo. Usa combinations.\n\nEjemplo: 1 2 3 4 5 y 9 → 2",
                 [("1 2 3 4 5\n9", "2"), ("2 2 2 2\n6", "4"), ("1 1\n2", "0")],
                 c('''
                 from itertools import combinations
                 nums = [int(x) for x in input().split()]
                 obj = int(input())
                 print(sum(1 for g in combinations(nums, 3) if sum(g) == obj))
                 '''), inicial="from itertools import combinations\n", requiere=["combinations"]),
    ]),
]

EXAMEN_E18 = [
    escribir("¿Qué imprime?", ["18 [9]", "18 [ 9 ]"], "Los dos next sacan 3 y 6 (3 × 6 = 18); en la lista queda el 9.",
             codigo="it = iter([3, 6, 9])\nprint(next(it) * next(it), list(it))", es_salida=True),
    escribir("Razona: ¿cuántas x se imprimen?", ["2", "dos"],
             "Cada next avanza hasta el siguiente yield: se imprimen las x de las vueltas 0 y 1.",
             codigo='def g():\n    for i in range(3):\n        print("x")\n        yield i\n\nit = g()\nnext(it)\nnext(it)',
             razon=True),
    escribir("¿Qué imprime?", "6", "Largos 1 + 2 + 3.",
             codigo='print(sum(len(p) for p in "a bb ccc".split()))', es_salida=True),
    escribir("Razona: ¿qué imprime?", ["(3, 6)", "(3,6)"], "zip(*) da las columnas; la última es (3, 6).",
             codigo="print(list(zip(*[[1, 2, 3], [4, 5, 6]]))[-1])", razon=True, es_salida=True),
    programa("Crea un generador cuadrados_hasta(tope) que entregue 1, 4, 9, 16... mientras no superen tope. Pide "
             "tope y muestra la lista.\n\nEjemplo: 20 → [1, 4, 9, 16]",
             [("20", "[1, 4, 9, 16]"), ("1", "[1]"), ("0", "[]")],
             "def cuadrados_hasta(tope):\n    n = 1\n    while n * n <= tope:\n        yield n * n\n        n += 1\n\n"
             "print(list(cuadrados_hasta(int(input()))))", requiere=["yield"]),
    programa("Pide palabras en una línea y muestra cuántas PAREJAS de palabras (de posiciones distintas, sin "
             "importar el orden) empiezan con la misma letra. Usa combinations.",
             [("sol sal mar sus", "3"), ("a b", "0"), ("aa ab ac", "3")],
             "from itertools import combinations\np = input().split()\nprint(sum(1 for a, b in combinations(p, 2) if a[0] == b[0]))",
             requiere=["combinations"]),
]

RELAMPAGO_E18 = [
    rapida(QI, "6", "it = iter([5, 6, 7])\nnext(it)\nprint(next(it))", 15),
    rapida(QI, ["[0, 2, 4]", "[0,2,4]"], "print(list(x * 2 for x in range(3)))", 15),
    rapida(QI, "3", 'print(sum(1 for c in "banana" if c == "a"))', 15),
    rapida(QI, "True", "print(any([0, 0, 1]))", 12),
    rapida(QI, "False", "print(all([1, 2, 0]))", 12),
    rapida(QI, "6", 'print(len(list(combinations("ABCD", 2))))', 20, _IT),
    rapida(QI, ["[1, 2, 3]", "[1,2,3]"], "print(list(accumulate([1, 1, 1])))", 15, _IT),
    rapida(QI, "ab-", 'it = iter("ab")\nprint(next(it, "-") + next(it, "-") + next(it, "-"))', 25),
    rapida(QI, ["[(5, 'x'), (6, 'y')]", "[(5,'x'),(6,'y')]"], 'print(list(enumerate("xy", 5)))', 20),
    rapida(QI, "6", "def g():\n    yield 1\n    yield 2\n\nprint(sum(g()) * 2)", 15),
]

_COLLATZ_1 = c('''
def collatz(n):
    while n != 1:
        yield n
        n = n // 2 if n % 2 == 0 else 3 * n + 1
    yield 1

n = int(input())
suc = list(collatz(n))
print(f"Pasos: {len(suc) - 1}")
print(f"Máximo: {max(suc)}")
''')
_COLLATZ_2 = _COLLATZ_1 + "\n" + c('''
from itertools import islice
k = int(input())
print("Inicio: " + " ".join(str(x) for x in islice(collatz(n), k)))
''')
_COLLATZ_3 = _COLLATZ_2 + "\n" + c('''
m = int(input())
record = max(range(1, m + 1), key=lambda x: len(list(collatz(x))))
print(f"Récord: {record} ({len(list(collatz(record))) - 1} pasos)")
''')
PROYECTO_E18 = proyecto(
    "La conjetura de Collatz",
    "Elige un número: si es par, divídelo entre 2; si es impar, multiplícalo por 3 y súmale 1. Repite. Nadie ha "
    "demostrado que SIEMPRE se llega a 1, pero se ha comprobado con trillones de números. Vas a explorarlo con un "
    "generador.",
    [
        hito("El generador",
             "Crea un generador collatz(n) que entregue la sucesión hasta el 1 (incluido). Pide n y muestra "
             "cuántos pasos hay hasta el 1 y el número más alto que aparece:\n\nPasos: 8\nMáximo: 16\n\n"
             "(para 6: 6 3 10 5 16 8 4 2 1)",
             [("6", "Pasos: 8\nMáximo: 16"), ("1", "Pasos: 0\nMáximo: 1"), ("7", "Pasos: 16\nMáximo: 52")],
             _COLLATZ_1, requiere=["yield"]),
        hito("Solo el comienzo",
             "Pide un segundo número k y muestra los primeros k valores de la sucesión. islice(gen, k) toma "
             "los primeros k de un generador (from itertools import islice).\n\n...\nInicio: 6 3 10 5",
             [("6\n4", "Pasos: 8\nMáximo: 16\nInicio: 6 3 10 5"), ("1\n3", "Pasos: 0\nMáximo: 1\nInicio: 1")],
             _COLLATZ_2, requiere=["islice"]),
        hito("El récord",
             "Pide un tercer número m y muestra qué número entre 1 y m tiene MÁS pasos (el menor si empatan):"
             "\n\n...\nRécord: 9 (19 pasos)",
             [("6\n4\n10", "Pasos: 8\nMáximo: 16\nInicio: 6 3 10 5\nRécord: 9 (19 pasos)"),
              ("1\n3\n3", "Pasos: 0\nMáximo: 1\nInicio: 1\nRécord: 3 (7 pasos)")],
             _COLLATZ_3, pista="max(range(1, m + 1), key=...) devuelve el primero si hay empate."),
    ])

DESAFIOS_A = [
    # ── Sección 16 ──────────────────────────────────────────────────────
    desafio("d46", 16, "La letra favorita",
            "Pide un texto y muestra la letra que más se repite (en minúsculas, sin contar espacios) y cuántas "
            "veces aparece. Si empatan, la que aparece primero.\n\nEjemplo: «Hola mundo» → o: 2",
            [("Hola mundo", "o: 2"), ("abc cba", "a: 2"), ("Zz", "z: 2")],
            'from collections import Counter\nletra, n = Counter(input().lower().replace(" ", "")).most_common(1)[0]\n'
            'print(f"{letra}: {n}")', inicial="from collections import Counter\n", requiere=["Counter"]),
    desafio("d47", 16, "Promedio móvil",
            "Una deque(maxlen=3) guarda solo los últimos 3 valores: al agregar un cuarto, sale el más viejo. Pide "
            "temperaturas en una línea (al menos 3) y, desde la tercera, muestra el promedio de las últimas 3 "
            "redondeado a 1 decimal, todos en una línea separados por espacios.\n\nEjemplo: 5 1 9 2 8 → 5.0 4.0 6.3",
            [("5 1 9 2 8", "5.0 4.0 6.3"), ("10 20 30 40", "20.0 30.0"), ("3 3 3", "3.0")],
            c('''
            from collections import deque
            v = deque(maxlen=3)
            r = []
            for t in input().split():
                v.append(int(t))
                if len(v) == 3:
                    r.append(str(round(sum(v) / 3, 1)))
            print(" ".join(r))
            '''), inicial="from collections import deque\n", requiere=["maxlen"]),
    desafio("d48", 16, "Familias de anagramas",
            "Pide palabras en una línea y agrupa las que son anagramas entre sí (mismas letras en otro orden). "
            "Muestra un grupo por línea, en el orden en que apareció su primera palabra.\n\n"
            "Ejemplo: amor roma sol mora los →\namor roma mora\nsol los",
            [("amor roma sol mora los", "amor roma mora\nsol los"), ("a b a", "a a\nb"), ("uno", "uno")],
            c('''
            from collections import defaultdict
            grupos = defaultdict(list)
            for p in input().split():
                grupos["".join(sorted(p))].append(p)
            for g in grupos.values():
                print(" ".join(g))
            '''), requiere=["defaultdict"], pista='Usa como clave las letras ordenadas: "".join(sorted(p)).'),
    # ── Sección 17 ──────────────────────────────────────────────────────
    desafio("d49", 17, "Contraseña fuerte",
            "Una contraseña es «Fuerte» si tiene al menos 8 caracteres, una mayúscula, una minúscula y un dígito; "
            "si no, es «Débil». re.search(patrón, texto) busca el patrón en cualquier parte del texto.",
            [("Python2026", "Fuerte"), ("python2026", "Débil"), ("Py26", "Débil"), ("PYTHONpython", "Débil")],
            c(r'''
            import re
            c = input()
            if len(c) >= 8 and re.search(r"[A-Z]", c) and re.search(r"[a-z]", c) and re.search(r"\d", c):
                print("Fuerte")
            else:
                print("Débil")
            '''), inicial="import re\n", requiere=["re."]),
    desafio("d50", 17, "Tabla de posiciones",
            "Pide n y n líneas «equipo puntos». Muestra la tabla de mayor a menor puntaje (si empatan, en el orden "
            "de entrada): la posición alineada a la derecha en 2, un punto y un espacio, el equipo a la izquierda "
            "en 10 y los puntos a la derecha en 4.\n\nEjemplo:\n 1. Azul         9\n 2. Rojo         5",
            [("2\nRojo 5\nAzul 9", f"{1:>2}. {'Azul':<10}{9:>4}\n{2:>2}. {'Rojo':<10}{5:>4}"),
             ("3\nA 1\nB 1\nC 30", f"{1:>2}. {'C':<10}{30:>4}\n{2:>2}. {'A':<10}{1:>4}\n{3:>2}. {'B':<10}{1:>4}")],
            c('''
            equipos = []
            for _ in range(int(input())):
                e, p = input().split()
                equipos.append((e, int(p)))
            equipos.sort(key=lambda x: x[1], reverse=True)
            for i, (e, p) in enumerate(equipos, 1):
                print(f"{i:>2}. {e:<10}{p:>4}")
            ''')),
    desafio("d51", 17, "Horas de estudio",
            "Pide un texto con tiempos como «1h 30m, 45m y 2h» y muestra el total en horas y minutos. Si el patrón "
            "tiene paréntesis, findall devuelve solo lo de adentro: re.findall(r\"(\\d+)h\", t) da las horas.\n\n"
            "Ejemplo: 1h 30m, 45m y 2h → Total: 4 h 15 min",
            [("1h 30m, 45m y 2h", "Total: 4 h 15 min"), ("10m", "Total: 0 h 10 min"), ("3h", "Total: 3 h 0 min")],
            c(r'''
            import re
            t = input()
            minutos = sum([int(h) for h in re.findall(r"(\d+)h", t)]) * 60
            minutos += sum([int(m) for m in re.findall(r"(\d+)m", t)])
            print(f"Total: {minutos // 60} h {minutos % 60} min")
            '''), inicial="import re\n", requiere=["findall"]),
    # ── Sección 18 ──────────────────────────────────────────────────────
    desafio("d52", 18, "Números pares de tres cifras",
            "Pide dígitos DISTINTOS en una línea. Muestra cuántos números de 3 cifras distintas se pueden formar "
            "con ellos que sean PARES y no empiecen con 0. Usa permutations.\n\nEjemplo: 0 1 2 → 3 (102, 120 y 210)",
            [("1 2 3", "2"), ("0 1 2", "3"), ("1 3 5 7", "0")],
            "from itertools import permutations\nd = input().split()\n"
            "print(sum(1 for p in permutations(d, 3) if p[0] != \"0\" and int(p[2]) % 2 == 0))",
            inicial="from itertools import permutations\n", requiere=["permutations"]),
    desafio("d53", 18, "El presupuesto",
            "Pide los gastos de cada día en una línea y después un presupuesto. Muestra en qué día (desde 1) el "
            "gasto ACUMULADO supera el presupuesto, o «Alcanzó». Usa accumulate.\n\nEjemplo: 10 20 30 40 y 55 → Día 3",
            [("10 20 30 40\n55", "Día 3"), ("5 5\n10", "Alcanzó"), ("50\n10", "Día 1")],
            c('''
            from itertools import accumulate
            gastos = [int(x) for x in input().split()]
            tope = int(input())
            dia = next((i for i, s in enumerate(accumulate(gastos), 1) if s > tope), None)
            print(f"Día {dia}" if dia else "Alcanzó")
            '''), inicial="from itertools import accumulate\n", requiere=["accumulate"]),
    desafio("d54", 18, "Fibonacci par",
            "Con un generador infinito de Fibonacci (0, 1, 1, 2, 3, 5, 8...), muestra la suma de los términos "
            "PARES que no superan n.\n\nEjemplo: 100 → 44 (0 + 2 + 8 + 34)",
            [("100", "44"), ("10", "10"), ("1", "0"), ("4000000", "4613732")],
            c('''
            def fib():
                a, b = 0, 1
                while True:
                    yield a
                    a, b = b, a + b

            n = int(input())
            total = 0
            for x in fib():
                if x > n:
                    break
                if x % 2 == 0:
                    total += x
            print(total)
            '''), requiere=["yield"]),
]

SECCIONES_A = [
    {"id": "e16", "numero": 16, "etapa": 4, "titulo": "Colecciones pro", "color": "#0891B2",
     "descripcion": "Counter, defaultdict, deque, namedtuple, pilas y colas",
     "lecciones": E16, "examen": EXAMEN_E16, "relampago": RELAMPAGO_E16, "proyecto": PROYECTO_E16,
     "nivel": {"nombre": "Experto en colecciones", "referencia": "PCPP1™: módulo collections", "avance": "Etapa 4"}},
    {"id": "e17", "numero": 17, "etapa": 4, "titulo": "Texto y patrones", "color": "#DB2777",
     "descripcion": "Métodos de texto, formato profesional y expresiones regulares",
     "lecciones": E17, "examen": EXAMEN_E17, "relampago": RELAMPAGO_E17, "proyecto": PROYECTO_E17,
     "nivel": {"nombre": "Cazador de patrones", "referencia": "PCPP1™: procesamiento de texto y re",
               "avance": "Etapa 4"}},
    {"id": "e18", "numero": 18, "etapa": 4, "titulo": "Iteradores y generadores", "color": "#65A30D",
     "descripcion": "iter, next, yield, expresiones generadoras, any, all, zip e itertools",
     "lecciones": E18, "examen": EXAMEN_E18, "relampago": RELAMPAGO_E18, "proyecto": PROYECTO_E18,
     "nivel": {"nombre": "Maestro de generadores", "referencia": "PCAP™/PCPP1™: iteradores y generadores",
               "avance": "Etapa 4"}},
]
