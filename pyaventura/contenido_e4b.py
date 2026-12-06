"""Etapa 4 (parte 2): secciones 19 y 20 — recursión avanzada, grafos y laberintos."""
from .contenido import QI, c, desafio, escribir, hito, info, leccion, opcion, programa, proyecto, rapida

# ──────────────────────────────────────────────────────────────────────────
# SECCIÓN 19 · Recursión y divide y vencerás
# ──────────────────────────────────────────────────────────────────────────
_UNIR = c('''
def unir(a, b):
    r = []
    i = j = 0
    while i < len(a) and j < len(b):
        if a[i] <= b[j]:
            r.append(a[i])
            i += 1
        else:
            r.append(b[j])
            j += 1
    return r + a[i:] + b[j:]
''') + "\n"

E19 = [
    leccion("e19l1", "Recursión con listas", [
        info("La lista se achica",
             "Una función recursiva puede resolver el primer elemento y dejar el resto, l[1:], a una llamada "
             "más pequeña. Caso base: la lista vacía.",
             c('''
             def suma(l):
                 if not l:
                     return 0
                 return l[0] + suma(l[1:])

             print(suma([4, 1, 5]))
             ''')),
        info("La pila de llamadas",
             "Cada llamada espera el resultado de la siguiente: suma([4, 1, 5]) = 4 + suma([1, 5]) = "
             "4 + 1 + suma([5]) = 4 + 1 + 5 + suma([]) = 10.", None),
        escribir("Razona: ¿qué imprime?", "3", "True vale 1 y False 0: se suma 1 por cada 2 de la lista.",
                 codigo="def cuenta(l, x):\n    if not l:\n        return 0\n    return (l[0] == x) + cuenta(l[1:], x)\n\n"
                        "print(cuenta([2, 5, 2, 2], 2))", razon=True, es_salida=True),
        escribir("Razona: ¿cuántas veces se llama a mayor (contando la primera) con [3, 9, 4, 1]?", ["4", "cuatro"],
                 "Se llama con 4, 3, 2 y 1 elementos; con 1 elemento es el caso base.",
                 codigo="def mayor(l):\n    if len(l) == 1:\n        return l[0]\n    m = mayor(l[1:])\n    return l[0] if l[0] > m else m",
                 razon=True),
        escribir("¿Qué imprime?", ["[3, 2, 1]", "[3,2,1]"], "Cada llamada pone el primer elemento AL FINAL de lo que devuelve el resto.",
                 codigo="def f(l):\n    if not l:\n        return []\n    return f(l[1:]) + [l[0]]\n\nprint(f([1, 2, 3]))", es_salida=True),
        escribir("Razona: ¿qué imprime?", "3", "Salta de 2 en 2: listas de 5, 3, 1 y 0 elementos. Suma 1 tres veces.",
                 codigo="def g(l):\n    if not l:\n        return 0\n    return 1 + g(l[2:])\n\nprint(g([7, 7, 7, 7, 7]))",
                 razon=True, es_salida=True),
        programa("Crea una función RECURSIVA aplanar(l) que reciba una lista con listas dentro (a cualquier "
                 "profundidad) y devuelva una lista simple. La lista se lee con json.loads.\n\n"
                 "Ejemplo: [1, [2, [3, 4]], 5] → [1, 2, 3, 4, 5]",
                 [("[1, [2, [3, 4]], 5]", "[1, 2, 3, 4, 5]"), ("[]", "[]"), ("[[[]], [7]]", "[7]")],
                 c('''
                 import json
                 lista = json.loads(input())

                 def aplanar(l):
                     r = []
                     for x in l:
                         if isinstance(x, list):
                             r += aplanar(x)
                         else:
                             r.append(x)
                     return r

                 print(aplanar(lista))
                 '''), inicial="import json\nlista = json.loads(input())\n", requiere=["def aplanar"],
                 pista="isinstance(x, list) dice si x es una lista."),
    ]),

    leccion("e19l2", "Recursión con textos", [
        info("Textos que se achican",
             "t[0] es la primera letra y t[1:] el resto. Un texto vacío suele ser el caso base.",
             c('''
             def invertir(t):
                 if t == "":
                     return ""
                 return invertir(t[1:]) + t[0]

             print(invertir("roma"))
             ''')),
        info("Los dos extremos",
             "Un palíndromo se revisa comparando la primera y la última letra y repitiendo con el centro: t[1:-1].",
             c('''
             def palindromo(t):
                 if len(t) <= 1:
                     return True
                 return t[0] == t[-1] and palindromo(t[1:-1])

             print(palindromo("reconocer"), palindromo("rodar"))
             ''')),
        escribir("¿Qué imprime?", "5", "Las vocales de «murcielago» son u, i, e, a y o.",
                 codigo='def v(t):\n    if not t:\n        return 0\n    return (t[0] in "aeiou") + v(t[1:])\n\nprint(v("murcielago"))',
                 es_salida=True),
        escribir("Razona: ¿qué imprime?", "edcba", 'f("abcde") = e + f("bcd") + a, y f("bcd") = d + c + b.',
                 codigo='def f(t):\n    if len(t) <= 1:\n        return t\n    return t[-1] + f(t[1:-1]) + t[0]\n\nprint(f("abcde"))',
                 razon=True, es_salida=True),
        escribir("¿Qué imprime?", "ssooll", "Cada letra se duplica y se sigue con el resto.",
                 codigo='def eco(t):\n    if not t:\n        return ""\n    return t[0] * 2 + eco(t[1:])\n\nprint(eco("sol"))',
                 es_salida=True),
        escribir("Razona: ¿cuántas veces se llama a palindromo (contando la primera) con «anilina»?", ["4", "cuatro"],
                 "Se llama con 7, 5, 3 y 1 letras; con 1 letra es el caso base.", razon=True),
        programa("Crea una función RECURSIVA binario(n) que devuelva n escrito en binario como texto: el último "
                 "dígito es n % 2 y lo de antes es binario(n // 2). Caso base: n < 2.\n\nEjemplo: 10 → 1010",
                 [("10", "1010"), ("1", "1"), ("0", "0"), ("255", "11111111")],
                 "def binario(n):\n    if n < 2:\n        return str(n)\n    return binario(n // 2) + str(n % 2)\n\n"
                 "print(binario(int(input())))", requiere=["def binario"]),
    ]),

    leccion("e19l3", "Merge sort: dividir y unir", [
        info("Unir dos listas ordenadas",
             "Dos listas ya ordenadas se unen en orden mirando solo el primero que queda en cada una: se toma el "
             "menor y se avanza en esa lista.",
             _UNIR + "print(unir([1, 4, 9], [2, 3, 10]))"),
        info("Divide y vencerás",
             "Merge sort parte la lista por la mitad, ordena cada mitad con merge sort y las une. Una lista de 0 o "
             "1 elementos ya está ordenada. Con 1000 elementos hace unas 10 000 comparaciones; burbuja, unas 500 000.",
             _UNIR + c('''
             def merge_sort(l):
                 if len(l) <= 1:
                     return l
                 m = len(l) // 2
                 return unir(merge_sort(l[:m]), merge_sort(l[m:]))

             print(merge_sort([5, 2, 8, 1, 9, 3]))
             ''')),
        escribir("Razona: ¿cuántas comparaciones a[i] <= b[j] hace unir([5, 6], [1, 2, 3])?", ["3", "tres"],
                 "5 se compara con 1, 2 y 3; ahí b se acaba y el 5 y el 6 se agregan sin comparar.", razon=True),
        escribir("¿Qué imprime?", "[9, 2] [7, 4, 5]", "len es 5, así que la mitad es 5 // 2 = 2.",
                 codigo="m = [9, 2, 7, 4, 5]\nprint(m[:len(m) // 2], m[len(m) // 2:])", es_salida=True),
        opcion("En merge_sort([8, 3, 5, 1]), ¿qué dos listas se unen en el ÚLTIMO paso?",
               ["[3, 8] y [1, 5]", "[8, 3] y [5, 1]", "[1, 3] y [5, 8]", "[3] y [1, 5, 8]"], 0,
               "Cada mitad llega ya ordenada: [8, 3] → [3, 8] y [5, 1] → [1, 5].", razon=True),
        escribir("Razona: merge sort con 8 elementos parte 8 → 4 → ... ¿En cuántos niveles se divide hasta "
                 "llegar a listas de 1?", ["3", "tres"], "8 → 4 → 2 → 1: tres divisiones.", razon=True),
        programa("Pide dos líneas de números YA ordenados y muéstralos unidos y ordenados, SIN sorted ni sort: "
                 "mira el primero que queda de cada lista.\n\nEjemplo: 1 4 9 y 2 3 10 → [1, 2, 3, 4, 9, 10]",
                 [("1 4 9\n2 3 10", "[1, 2, 3, 4, 9, 10]"), ("5\n1 2", "[1, 2, 5]"), ("1 1\n1", "[1, 1, 1]")],
                 "a = [int(x) for x in input().split()]\nb = [int(x) for x in input().split()]\n" + _UNIR +
                 "print(unir(a, b))", requiere=["while"]),
    ], minutos=5),

    leccion("e19l4", "Quicksort con pivote", [
        info("Elegir un pivote",
             "Quicksort toma un PIVOTE (aquí, el primer elemento) y separa el resto en menores y mayores o "
             "iguales. Ordena cada parte con quicksort y junta: menores + [pivote] + mayores.",
             c('''
             def quicksort(l):
                 if len(l) <= 1:
                     return l
                 p = l[0]
                 menores = [x for x in l[1:] if x < p]
                 mayores = [x for x in l[1:] if x >= p]
                 return quicksort(menores) + [p] + quicksort(mayores)

             print(quicksort([5, 2, 8, 1, 9, 3]))
             ''')),
        info("El peor caso",
             "Si la lista ya está ordenada y el pivote es el primero, todos los demás caen en «mayores»: cada "
             "paso solo saca un elemento y quicksort se vuelve tan lento como burbuja.", None),
        escribir("Razona: en quicksort([5, 2, 8, 1, 9, 3]) con pivote 5, ¿qué lista queda en menores?",
                 ["[2, 1, 3]", "[2,1,3]"], "Se recorre el resto en orden y pasan los menores que 5: 2, 1 y 3.", razon=True),
        escribir("Razona: ¿cuántas veces se elige un pivote al ordenar [1, 2, 3, 4]?", ["3", "tres"],
                 "Pivote 1 con [2, 3, 4] en mayores; pivote 2 con [3, 4]; pivote 3 con [4]. Con [4] ya no hace falta.",
                 razon=True),
        escribir("¿Qué imprime?", "[2, 4] [9]", "El 7 es el pivote: no entra en ninguna de las dos listas.",
                 codigo="l = [7, 2, 9, 4]\nprint([x for x in l[1:] if x < l[0]], [x for x in l[1:] if x >= l[0]])",
                 es_salida=True),
        opcion("¿Qué pasa si en mayores se usa x > p en vez de x >= p?",
               ["Se pierden los repetidos iguales al pivote", "Nada cambia", "Ordena de mayor a menor", "Da un error"], 0,
               "Un valor igual al pivote no es < p ni > p: no entra en ninguna lista y desaparece.", razon=True),
        programa("Ordena palabras por LARGO con quicksort (pivote: la primera palabra; menores: las más cortas; si "
                 "empatan en largo van a mayores). Muestra las palabras separadas por espacios.\n\n"
                 "Ejemplo: ratón sol elefante oso → sol oso ratón elefante",
                 [("ratón sol elefante oso", "sol oso ratón elefante"), ("b a", "b a"), ("uno", "uno")],
                 c('''
                 def quicksort(l):
                     if len(l) <= 1:
                         return l
                     p = l[0]
                     menores = [x for x in l[1:] if len(x) < len(p)]
                     mayores = [x for x in l[1:] if len(x) >= len(p)]
                     return quicksort(menores) + [p] + quicksort(mayores)

                 print(" ".join(quicksort(input().split())))
                 '''), requiere=["def"]),
    ]),

    leccion("e19l5", "Torres de Hanói y memoria", [
        info("Torres de Hanói",
             "Para mover n discos de A a C usando B: mueve n - 1 discos de A a B, el disco grande de A a C y los "
             "n - 1 de B a C. Son 2ⁿ - 1 movimientos.",
             c('''
             def hanoi(n, a, b, c):
                 if n == 0:
                     return
                 hanoi(n - 1, a, c, b)
                 print(f"Disco {n}: {a} -> {c}")
                 hanoi(n - 1, b, a, c)

             hanoi(2, "A", "B", "C")
             ''')),
        info("Recordar resultados",
             "fib recursivo repite cálculos: fib(30) hace más de un millón de llamadas. Si cada resultado se "
             "guarda en un diccionario (memoización), cada valor se calcula una sola vez.",
             c('''
             memo = {}

             def fib(n):
                 if n < 2:
                     return n
                 if n not in memo:
                     memo[n] = fib(n - 1) + fib(n - 2)
                 return memo[n]

             print(fib(80))
             ''')),
        escribir("Razona: ¿cuántos movimientos necesita Hanói con 5 discos?", ["31", "treinta y uno"],
                 "2⁵ - 1 = 31.", razon=True),
        escribir('Razona: con hanoi(3, "A", "B", "C"), ¿a qué torre va el PRIMER movimiento? (A, B o C)', "C",
                 "hanoi(3) llama a hanoi(2, A, C, B), que llama a hanoi(1, A, B, C): el disco 1 va de A a C.",
                 razon=True),
        escribir("Razona: ¿qué imprime?", "15", "fib(5) sin memoria se llama 15 veces: muchas se repiten.",
                 codigo="llamadas = 0\n\ndef f(n):\n    global llamadas\n    llamadas += 1\n    if n < 2:\n        return n\n"
                        "    return f(n - 1) + f(n - 2)\n\nf(5)\nprint(llamadas)", razon=True, es_salida=True),
        escribir("Razona: ¿qué imprime?", "9",
                 "Con memoria: fib(5), 4, 3, 2, 1, 0, otra vez 1 (desde fib(3)), y fib(2) y fib(3) ya guardados: 9.",
                 codigo="memo = {}\nllamadas = [0]\n\ndef fib(n):\n    llamadas[0] += 1\n    if n < 2:\n        return n\n"
                        "    if n not in memo:\n        memo[n] = fib(n - 1) + fib(n - 2)\n    return memo[n]\n\nfib(5)\nprint(llamadas[0])",
                 razon=True, es_salida=True),
        programa("Una escalera se sube de 1 o de 2 escalones por paso. Pide n y muestra de cuántas formas distintas "
                 "se puede subir. Usa recursión con memoización (n puede ser 70).\n\nEjemplo: 4 → 5",
                 [("1", "1"), ("2", "2"), ("4", "5"), ("70", "308061521170129")],
                 c('''
                 memo = {}

                 def formas(n):
                     if n <= 1:
                         return 1
                     if n not in memo:
                         memo[n] = formas(n - 1) + formas(n - 2)
                     return memo[n]

                 print(formas(int(input())))
                 '''), requiere=["def formas"],
                 pista="Para llegar al escalón n, el último paso vino del n - 1 o del n - 2."),
    ], minutos=5),
]

EXAMEN_E19 = [
    escribir("¿Qué imprime?", "24", "Multiplica todos: 2 × 3 × 4; la lista vacía da 1.",
             codigo="def f(l):\n    if not l:\n        return 1\n    return l[0] * f(l[1:])\n\nprint(f([2, 3, 4]))", es_salida=True),
    escribir("Razona: ¿qué imprime?", "baba", "g invierte el texto: «abab» al revés es «baba».",
             codigo='def g(t):\n    if len(t) <= 1:\n        return t\n    return g(t[1:]) + t[0]\n\nprint(g("ab" * 2))',
             razon=True, es_salida=True),
    escribir("Razona: en Hanói con 4 discos, ¿cuántas veces se mueve el disco 1 (el más chico)?", ["8", "ocho"],
             "Se mueve en un movimiento de cada dos: 2³ = 8 de los 15.", razon=True),
    opcion("¿Cuántos pivotes elige quicksort (pivote: el primero) para ordenar [9, 8, 7, 6]?",
           ["3", "2", "4", "1"], 0, "9 deja [8, 7, 6] en menores; 8 deja [7, 6]; 7 deja [6]. Tres pivotes.", razon=True),
    programa("Crea una función RECURSIVA suma_anidada(l) que sume los números de una lista con listas dentro. La "
             "lista se lee con json.loads.\n\nEjemplo: [1, [2, 3], [[4]]] → 10",
             [("[1, [2, 3], [[4]]]", "10"), ("[]", "0"), ("[[5], 5]", "10")],
             "import json\n\ndef suma_anidada(l):\n    t = 0\n    for x in l:\n        t += suma_anidada(x) if isinstance(x, list) else x\n"
             "    return t\n\nprint(suma_anidada(json.loads(input())))", requiere=["def suma_anidada"]),
    programa("Pide números en una línea y ordénalos con MERGE SORT (sin sorted ni sort). Muestra la lista.",
             [("5 2 9 1", "[1, 2, 5, 9]"), ("3", "[3]"), ("2 2 1", "[1, 2, 2]")],
             _UNIR + "def merge_sort(l):\n    if len(l) <= 1:\n        return l\n    m = len(l) // 2\n"
             "    return unir(merge_sort(l[:m]), merge_sort(l[m:]))\n\nprint(merge_sort([int(x) for x in input().split()]))",
             requiere=["def"]),
]

RELAMPAGO_E19 = [
    rapida("Hanói con 3 discos: ¿cuántos movimientos?", ["7", "siete"], segundos=12),
    rapida(QI, "4", "def f(n):\n    return 0 if n == 0 else 1 + f(n // 2)\n\nprint(f(8))", 25),
    rapida(QI, "alo", 'def r(t):\n    return t if len(t) < 2 else r(t[1:]) + t[0]\n\nprint(r("ola"))', 20),
    rapida("Merge sort con 16 elementos: ¿en cuántos niveles se divide hasta llegar a 1?", ["4", "cuatro"], segundos=15),
    rapida(QI, "10", "def s(l):\n    return 0 if not l else l[0] + s(l[1:])\n\nprint(s([1, 2, 3, 4]))", 20),
    rapida("Al unir [1, 5] y [2, 3] en orden, ¿cuál es el TERCER número?", ["3", "tres"], segundos=15),
    rapida(QI, ["[1]", "[ 1 ]"], "print([x for x in [4, 1, 6] if x < 4])", 12),
    rapida(QI, "27", "def p(b, e):\n    return 1 if e == 0 else b * p(b, e - 1)\n\nprint(p(3, 3))", 20),
    rapida("Hanói con 6 discos: ¿cuántos movimientos?", ["63"], segundos=15),
    rapida(QI, "1234", 'def c(n):\n    if n == 0:\n        return ""\n    return c(n - 1) + str(n)\n\nprint(c(4))', 25),
]

_MON_1 = c('''
monedas = [int(x) for x in input().split()]
monto = int(input())

def formas(m, l):
    if m == 0:
        return 1
    if m < 0 or not l:
        return 0
    return formas(m - l[0], l) + formas(m, l[1:])

print(f"Formas: {formas(monto, monedas)}")
''')
_MON_2 = _MON_1 + "\n" + c('''
memo = {}

def minimo(m):
    if m == 0:
        return []
    if m in memo:
        return memo[m]
    mejor = None
    for x in monedas:
        if x <= m:
            resto = minimo(m - x)
            if resto is not None and (mejor is None or len(resto) + 1 < len(mejor)):
                mejor = [x] + resto
    memo[m] = mejor
    return mejor

mejor = minimo(monto)
if mejor is None:
    print("Imposible")
else:
    print(f"Mínimo: {len(mejor)} monedas")
''')
_MON_3 = _MON_2 + "\n" + c('''
if mejor is not None:
    print("Monedas: " + " ".join(str(x) for x in sorted(mejor, reverse=True)))
''')
PROYECTO_E19 = proyecto(
    "La máquina del vuelto",
    "Una máquina tiene monedas de ciertos valores (sin límite de cantidad) y debe pagar un monto exacto. ¿De "
    "cuántas formas puede hacerlo? ¿Cuál usa menos monedas? Lo vas a resolver con recursión y memoria.",
    [
        hito("Contar formas",
             "Pide los valores de las monedas en una línea y después el monto. Cuenta de cuántas formas se puede "
             "pagar (el orden no importa) con una función recursiva: o usas la primera moneda (y sigues con el "
             "monto menor), o la descartas (y sigues con las demás).\n\nFormas: 11\n\n(monedas 1 2 5, monto 11)",
             [("1 2 5\n11", "Formas: 11"), ("2 5\n3", "Formas: 0"), ("1 3 4\n6", "Formas: 4")],
             _MON_1, requiere=["def formas"]),
        hito("La menor cantidad",
             "Agrega la menor cantidad de monedas necesaria, o «Imposible». Usa recursión con un diccionario de "
             "memoria (para cada monto, la mejor lista de monedas).\n\n...\nMínimo: 3 monedas",
             [("1 2 5\n11", "Formas: 11\nMínimo: 3 monedas"), ("2 5\n3", "Formas: 0\nImposible"),
              ("1 3 4\n6", "Formas: 4\nMínimo: 2 monedas")],
             _MON_2, requiere=["memo"]),
        hito("¿Cuáles monedas?",
             "Si se puede pagar, muestra esas monedas de mayor a menor:\n\n...\nMonedas: 5 5 1",
             [("1 2 5\n11", "Formas: 11\nMínimo: 3 monedas\nMonedas: 5 5 1"), ("2 5\n3", "Formas: 0\nImposible"),
              ("1 3 4\n6", "Formas: 4\nMínimo: 2 monedas\nMonedas: 3 3")],
             _MON_3),
    ])

# ──────────────────────────────────────────────────────────────────────────
# SECCIÓN 20 · Grafos y laberintos
# ──────────────────────────────────────────────────────────────────────────
_BFS_LAB = c('''
from collections import deque
lab = ["S.#",
       ".##",
       "..E"]
dist = {(0, 0): 0}
cola = deque([(0, 0)])
while cola:
    f, c = cola.popleft()
    for nf, nc in [(f - 1, c), (f + 1, c), (f, c - 1), (f, c + 1)]:
        if 0 <= nf < 3 and 0 <= nc < 3 and lab[nf][nc] != "#" and (nf, nc) not in dist:
            dist[(nf, nc)] = dist[(f, c)] + 1
            cola.append((nf, nc))
print(dist[(2, 2)])
''')

E20 = [
    leccion("e20l1", "Mapas en cuadrícula", [
        info("Listas de textos como mapas",
             "Un mapa se guarda como lista de textos (o de listas): mapa[f][c] es la fila f, columna c. len(mapa) "
             "da las filas y len(mapa[0]) las columnas.",
             'mapa = ["#..#",\n        "..#.",\n        "...."]\nprint(mapa[1][2], len(mapa), len(mapa[0]))'),
        info("Vecinos",
             "Los 4 vecinos de (f, c) son (f-1, c), (f+1, c), (f, c-1) y (f, c+1). Antes de usarlos hay que "
             "revisar que no se salgan del mapa.",
             c('''
             def vecinos(f, c, filas, cols):
                 for df, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                     nf, nc = f + df, c + dc
                     if 0 <= nf < filas and 0 <= nc < cols:
                         yield nf, nc

             print(list(vecinos(0, 0, 3, 4)))
             ''')),
        escribir("¿Qué imprime?", "eb", "m[2][0] es la e (fila 2) y m[0][1] la b.",
                 codigo='m = ["ab", "cd", "ef"]\nprint(m[2][0] + m[0][1])', es_salida=True),
        escribir("Razona: ¿qué imprime?", "4", "Hay dos # en la primera fila y dos en la última.",
                 codigo='m = ["#.#", "...", "#.#"]\nprint(sum(fila.count("#") for fila in m))', razon=True, es_salida=True),
        escribir("Razona: en un mapa de 5 × 5, ¿cuántos vecinos (sin diagonales) tiene una casilla del BORDE que no "
                 "es esquina?", ["3", "tres"], "Le falta el vecino que quedaría fuera del mapa.", razon=True),
        escribir("Razona: ¿qué imprime?", ["[1, 4, 2, 5, 3, 6]", "[1,4,2,5,3,6]"],
                 "El for de afuera recorre columnas: primero la columna 0 (1 y 4), después la 1 y la 2.",
                 codigo="m = [[1, 2, 3], [4, 5, 6]]\nprint([m[f][c] for c in range(3) for f in range(2)])",
                 razon=True, es_salida=True),
        programa("Buscaminas: pide filas y columnas y después el mapa, una fila por línea (* mina, . vacío). Muestra "
                 "el mapa cambiando cada . por la cantidad de minas en sus 8 vecinos (con diagonales).\n\n"
                 "Ejemplo:\n*..\n...\n..*\n→\n*10\n121\n01*",
                 [("3 3\n*..\n...\n..*", "*10\n121\n01*"), ("1 2\n.*", "1*"), ("2 2\n..\n..", "00\n00")],
                 c('''
                 f, c = map(int, input().split())
                 m = [input() for _ in range(f)]
                 for i in range(f):
                     fila = ""
                     for j in range(c):
                         if m[i][j] == "*":
                             fila += "*"
                         else:
                             n = 0
                             for di in (-1, 0, 1):
                                 for dj in (-1, 0, 1):
                                     a, b = i + di, j + dj
                                     if 0 <= a < f and 0 <= b < c and m[a][b] == "*":
                                         n += 1
                             fila += str(n)
                     print(fila)
                 '''), requiere=["for"]),
    ], minutos=5),

    leccion("e20l2", "Grafos: puntos y conexiones", [
        info("¿Qué es un grafo?",
             "Un GRAFO son puntos (nodos) unidos por conexiones (aristas): ciudades y rutas, amigos en una red "
             "social. Se guarda con un diccionario: cada nodo tiene la lista de sus vecinos.",
             'red = {"Ana": ["Leo", "Mia"], "Leo": ["Ana"], "Mia": ["Ana", "Teo"], "Teo": ["Mia"]}\n'
             'print(len(red["Ana"]))\nprint("Teo" in red["Leo"])'),
        info("Construir el grafo",
             "Si la conexión va en ambos sentidos, al leer «A B» se agrega B a los vecinos de A y A a los de B.",
             c('''
             from collections import defaultdict
             g = defaultdict(list)
             for a, b in [("A", "B"), ("B", "C"), ("A", "C")]:
                 g[a].append(b)
                 g[b].append(a)
             print(dict(g))
             ''')),
        escribir("Razona: ¿qué imprime?", "Ana", "Ana y Mia tienen 2 amigos; con empate, max devuelve el primero.",
                 codigo='red = {"Ana": ["Leo", "Mia"], "Leo": ["Ana"], "Mia": ["Ana", "Teo"], "Teo": ["Mia"]}\n'
                        'print(max(red, key=lambda n: len(red[n])))', razon=True, es_salida=True),
        escribir("Razona: ¿qué imprime?", ["['Mia']", "[ 'Mia' ]"],
                 "Los amigos de Leo son [Ana]; los amigos de Ana son Leo y Mia; sin Leo queda Mia.",
                 codigo='red = {"Ana": ["Leo", "Mia"], "Leo": ["Ana"], "Mia": ["Ana", "Teo"], "Teo": ["Mia"]}\n'
                        'print(sorted({y for x in red["Leo"] for y in red[x]} - {"Leo"}))', razon=True, es_salida=True),
        escribir("Razona: 4 nodos, cada uno conectado con TODOS los demás. ¿Cuántas conexiones hay?", ["6", "seis"],
                 "Cada nodo tiene 3 vecinos: 4 × 3 = 12, pero así cada conexión se cuenta dos veces: 6.", razon=True),
        escribir("Razona: un grafo tiene 7 conexiones de ida y vuelta. Si sumas la cantidad de vecinos de todos los "
                 "nodos, ¿qué número obtienes?", ["14", "catorce"],
                 "Cada conexión suma un vecino en cada uno de sus dos extremos: 7 × 2.", razon=True),
        programa("Pide n y n líneas «A B» (amistades). Después pide un nombre y muestra sus amigos en orden "
                 "alfabético separados por coma y espacio, o «Sin amigos».",
                 [("3\nAna Leo\nMia Ana\nLeo Teo\nAna", "Leo, Mia"), ("1\nA B\nC", "Sin amigos"),
                  ("2\nX Y\nY Z\nY", "X, Z")],
                 c('''
                 from collections import defaultdict
                 g = defaultdict(list)
                 for _ in range(int(input())):
                     a, b = input().split()
                     g[a].append(b)
                     g[b].append(a)
                 amigos = sorted(g[input()])
                 print(", ".join(amigos) if amigos else "Sin amigos")
                 '''), requiere=["append"]),
    ]),

    leccion("e20l3", "Recorrido en anchura (BFS)", [
        info("Explorar por capas",
             "BFS (búsqueda en anchura) visita primero los vecinos del inicio, después los vecinos de esos, y así. "
             "Usa una COLA (deque) y un set de visitados.",
             c('''
             from collections import deque
             g = {"A": ["B", "C"], "B": ["D"], "C": ["D"], "D": []}
             visitados = {"A"}
             cola = deque(["A"])
             while cola:
                 n = cola.popleft()
                 print(n, end=" ")
                 for v in g[n]:
                     if v not in visitados:
                         visitados.add(v)
                         cola.append(v)
             ''')),
        info("Distancias",
             "Si cada nodo guarda su distancia (la del nodo que lo descubrió + 1), BFS da la MENOR cantidad de "
             "pasos desde el inicio hasta cada nodo.",
             c('''
             from collections import deque
             g = {"A": ["B", "C"], "B": ["D"], "C": ["D"], "D": []}
             dist = {"A": 0}
             cola = deque(["A"])
             while cola:
                 n = cola.popleft()
                 for v in g[n]:
                     if v not in dist:
                         dist[v] = dist[n] + 1
                         cola.append(v)
             print(dist)
             ''')),
        escribir("Razona: g = {1: [3, 2], 2: [5], 3: [4], 4: [], 5: [6], 6: []}. ¿En qué orden visita BFS desde 1? "
                 "(números separados por espacios)", ["1 3 2 4 5 6", "1, 3, 2, 4, 5, 6"],
                 "Cola: 3, 2 → del 3 entra 4 → del 2 entra 5 → 4 → del 5 entra 6 → 6.", razon=True),
        escribir("Razona: en ese mismo grafo, ¿cuántos pasos mínimos hay de 1 a 6?", ["3", "tres"],
                 "1 → 2 → 5 → 6.", razon=True),
        escribir("¿Qué imprime?", "3", "A → B → C → E y A → B → D → E miden 3.",
                 codigo=c('''
                 from collections import deque
                 g = {"A": ["B"], "B": ["C", "D"], "C": ["E"], "D": ["E"], "E": []}
                 dist = {"A": 0}
                 cola = deque(["A"])
                 while cola:
                     n = cola.popleft()
                     for v in g[n]:
                         if v not in dist:
                             dist[v] = dist[n] + 1
                             cola.append(v)
                 print(dist["E"])
                 '''), es_salida=True),
        opcion("Si BFS no guarda los visitados y el grafo tiene un ciclo (A–B–C–A), ¿qué pasa?",
               ["Vuelve a meter nodos en la cola sin fin", "Termina igual, pero más rápido", "Visita cada nodo una vez",
                "Da un error al empezar"], 0,
               "Sin visitados, A descubre a B, B a C, C a A otra vez... la cola nunca se vacía.", razon=True),
        programa("Pide n y n líneas «A B» (caminos de ida y vuelta entre pueblos). Después pide el pueblo de inicio y "
                 "muestra a cuántos OTROS pueblos se puede llegar.",
                 [("4\nA B\nB C\nD E\nC A\nA", "2"), ("2\nX Y\nY Z\nZ", "2"), ("1\nP Q\nR", "0")],
                 c('''
                 from collections import defaultdict, deque
                 g = defaultdict(list)
                 for _ in range(int(input())):
                     a, b = input().split()
                     g[a].append(b)
                     g[b].append(a)
                 inicio = input()
                 vistos = {inicio}
                 cola = deque([inicio])
                 while cola:
                     n = cola.popleft()
                     for v in g[n]:
                         if v not in vistos:
                             vistos.add(v)
                             cola.append(v)
                 print(len(vistos) - 1)
                 '''), requiere=["popleft"]),
    ], minutos=5),

    leccion("e20l4", "El camino más corto en un laberinto", [
        info("BFS en una cuadrícula",
             "Cada casilla libre es un nodo y sus vecinos son las casillas libres de al lado. BFS desde la entrada "
             "da los pasos mínimos hasta cada casilla.", _BFS_LAB),
        info("Sin salida",
             "Si BFS termina y la salida nunca entró en el diccionario de distancias, no hay camino. Por eso se "
             "revisa con in antes de leer la distancia.", None),
        escribir("Razona: ¿cuántos pasos mínimos hay de S a E?", ["4", "cuatro"],
                 "La pared del centro no estorba: 2 pasos a la derecha y 2 hacia abajo.",
                 codigo="S..\n.#.\n..E", razon=True),
        escribir("Razona: ¿cuántos pasos mínimos hay de S a E?", ["6", "seis"],
                 "La pared obliga a bajar hasta la última fila, cruzar y volver a subir: 2 + 2 + 2.",
                 codigo="S#E\n.#.\n...", razon=True),
        escribir("Razona: ¿hay camino de S a E? (Sí o No)", ["No", "no"],
                 "Desde S solo se llega a la casilla de su derecha; todo lo demás está rodeado de paredes.",
                 codigo="S.#\n##.\n..E", razon=True),
        opcion("¿Por qué BFS encuentra el camino MÁS CORTO?",
               ["Porque saca de la cola primero todas las casillas a 1 paso, después las de 2, y así",
                "Porque siempre va hacia la salida", "Porque prueba todos los caminos posibles",
                "Porque usa recursión"], 0,
               "La cola mantiene el orden por distancia: la primera vez que llega a una casilla, llega por el camino más corto.",
               razon=True),
        programa("Pide filas y columnas y después el laberinto (S inicio, E salida, # pared, . libre). Muestra los "
                 "pasos mínimos de S a E, o «Sin salida».",
                 [("3 3\nS.#\n.##\n..E", "4"), ("2 3\nS#E\n.#.", "Sin salida"), ("1 2\nSE", "1")],
                 c('''
                 from collections import deque
                 filas, cols = map(int, input().split())
                 lab = [input() for _ in range(filas)]
                 for f in range(filas):
                     for c in range(cols):
                         if lab[f][c] == "S":
                             inicio = (f, c)
                         elif lab[f][c] == "E":
                             salida = (f, c)
                 dist = {inicio: 0}
                 cola = deque([inicio])
                 while cola:
                     f, c = cola.popleft()
                     for nf, nc in [(f - 1, c), (f + 1, c), (f, c - 1), (f, c + 1)]:
                         if 0 <= nf < filas and 0 <= nc < cols and lab[nf][nc] != "#" and (nf, nc) not in dist:
                             dist[(nf, nc)] = dist[(f, c)] + 1
                             cola.append((nf, nc))
                 print(dist[salida] if salida in dist else "Sin salida")
                 '''), requiere=["popleft"]),
    ], minutos=5),

    leccion("e20l5", "Rellenar regiones (DFS)", [
        info("Profundidad primero",
             "DFS (búsqueda en profundidad) avanza todo lo posible por un camino antes de volver atrás. Se programa "
             "con recursión o con una PILA en lugar de la cola.",
             c('''
             g = {"A": ["B", "C"], "B": ["D"], "C": [], "D": []}

             def dfs(n, vistos):
                 vistos.append(n)
                 for v in g[n]:
                     if v not in vistos:
                         dfs(v, vistos)
                 return vistos

             print(dfs("A", []))
             ''')),
        info("Contar islas",
             "Para contar regiones (como islas en un mapa) se recorre cada casilla: si es tierra no visitada, es "
             "una isla nueva y se «pinta» toda su región con DFS o BFS.", None),
        escribir("Razona: g = {1: [2, 3], 2: [4], 3: [5], 4: [], 5: []}. ¿En qué orden visita DFS recursivo desde 1? "
                 "(números separados por espacios)", ["1 2 4 3 5", "1, 2, 4, 3, 5"],
                 "Desde 1 baja al 2 y al 4 antes de volver al 3 y al 5.", razon=True),
        escribir("Razona: con el mismo grafo, ¿en qué orden visita BFS desde 1?", ["1 2 3 4 5", "1, 2, 3, 4, 5"],
                 "BFS visita por capas: primero 2 y 3, después 4 y 5.", razon=True),
        escribir("Razona: ¿cuántas islas hay? (las # se unen por arriba, abajo, izquierda y derecha)", ["4", "cuatro"],
                 "Esquina superior izquierda (3 casillas), columna derecha arriba (2), el # del centro y el # de abajo "
                 "a la derecha, que no toca a nadie.",
                 codigo="##..#\n#...#\n..#..\n....#", razon=True),
        escribir("¿Qué imprime?", ["['A', 'C', 'D', 'B']", "['A','C','D','B']"],
                 "Desde A va primero a C (está primero en la lista), de C baja a D y recién después vuelve a B.",
                 codigo=c('''
                 g = {"A": ["C", "B"], "B": ["D"], "C": ["D"], "D": []}

                 def dfs(n, vistos):
                     vistos.append(n)
                     for v in g[n]:
                         if v not in vistos:
                             dfs(v, vistos)
                     return vistos

                 print(dfs("A", []))
                 '''), es_salida=True),
        programa("Contar islas: pide filas y columnas y el mapa (# tierra, . agua). Muestra cuántas islas hay "
                 "(unidas por los 4 lados).",
                 [("4 5\n##..#\n#...#\n..#..\n....#", "4"), ("2 2\n..\n..", "0"), ("2 2\n#.\n.#", "2")],
                 c('''
                 filas, cols = map(int, input().split())
                 mapa = [input() for _ in range(filas)]
                 vistos = set()
                 islas = 0
                 for f in range(filas):
                     for c in range(cols):
                         if mapa[f][c] == "#" and (f, c) not in vistos:
                             islas += 1
                             pila = [(f, c)]
                             vistos.add((f, c))
                             while pila:
                                 a, b = pila.pop()
                                 for x, y in [(a - 1, b), (a + 1, b), (a, b - 1), (a, b + 1)]:
                                     if 0 <= x < filas and 0 <= y < cols and mapa[x][y] == "#" and (x, y) not in vistos:
                                         vistos.add((x, y))
                                         pila.append((x, y))
                 print(islas)
                 '''), requiere=["for"]),
    ], minutos=5),
]

EXAMEN_E20 = [
    escribir("¿Qué imprime?", "be", "Toma la columna 1 de cada fila.",
             codigo='m = ["abc", "def"]\nprint("".join(m[f][1] for f in range(2)))', es_salida=True),
    escribir('Razona: g = {"A": ["B", "C"], "B": ["D"], "C": ["D", "E"], "D": ["F"], "E": ["F"], "F": []}. '
             "¿Cuántos pasos mínimos hay de A a F?", ["3", "tres"], "A → B → D → F (o A → C → E → F).", razon=True),
    escribir("Razona: ¿cuántas islas hay? (unión por los 4 lados)", ["5", "cinco"],
             "Ningún # toca a otro por un lado: solo por las diagonales, que no cuentan.", codigo="#.#\n.#.\n#.#", razon=True),
    opcion("En un BFS cambias la deque por una lista y popleft() por pop(). ¿Qué recorrido obtienes?",
           ["Uno en profundidad, como DFS", "El mismo BFS", "Ninguno: da un error", "Uno en orden alfabético"], 0,
           "pop() saca el ÚLTIMO que entró: la cola se convierte en pila.", razon=True),
    programa("Pide n y n líneas «A B» (conexiones de ida y vuelta) y después dos nodos X e Y. Muestra la menor "
             "cantidad de conexiones para ir de X a Y, o «Sin conexión».",
             [("4\nA B\nB C\nC D\nA D\nA\nC", "2"), ("1\nA B\nA\nZ", "Sin conexión"), ("1\nA B\nA\nA", "0")],
             c('''
             from collections import defaultdict, deque
             g = defaultdict(list)
             for _ in range(int(input())):
                 a, b = input().split()
                 g[a].append(b)
                 g[b].append(a)
             x, y = input(), input()
             dist = {x: 0}
             cola = deque([x])
             while cola:
                 n = cola.popleft()
                 for v in g[n]:
                     if v not in dist:
                         dist[v] = dist[n] + 1
                         cola.append(v)
             print(dist[y] if y in dist else "Sin conexión")
             ''')),
    programa("Pide filas y columnas y un mapa (# tierra, . agua). Muestra el TAMAÑO (en casillas) de la isla más "
             "grande, o 0 si no hay tierra.",
             [("3 4\n##..\n#..#\n...#", "3"), ("1 1\n.", "0"), ("2 3\n###\n#.#", "5")],
             c('''
             filas, cols = map(int, input().split())
             mapa = [input() for _ in range(filas)]
             vistos = set()
             mayor = 0
             for f in range(filas):
                 for c in range(cols):
                     if mapa[f][c] == "#" and (f, c) not in vistos:
                         pila = [(f, c)]
                         vistos.add((f, c))
                         tam = 0
                         while pila:
                             a, b = pila.pop()
                             tam += 1
                             for x, y in [(a - 1, b), (a + 1, b), (a, b - 1), (a, b + 1)]:
                                 if 0 <= x < filas and 0 <= y < cols and mapa[x][y] == "#" and (x, y) not in vistos:
                                     vistos.add((x, y))
                                     pila.append((x, y))
                         mayor = max(mayor, tam)
             print(mayor)
             ''')),
]

_DQ = "from collections import deque\n"
RELAMPAGO_E20 = [
    rapida(QI, "z", 'm = ["xy", "zw"]\nprint(m[1][0])', 12),
    rapida("Casilla de una esquina: ¿cuántos vecinos tiene (sin diagonales)?", ["2", "dos"], segundos=12),
    rapida("Casilla del centro de un mapa: ¿cuántos vecinos tiene CON diagonales?", ["8", "ocho"], segundos=12),
    rapida(QI, "5", 'g = {"A": ["B", "C"], "B": [], "C": []}\nprint(len(g["A"]) + len(g))', 15),
    rapida("5 conexiones de ida y vuelta: ¿cuánto suman los vecinos de todos los nodos?", ["10", "diez"], segundos=15),
    rapida("Grafo en línea A–B–C–D: ¿distancia de A a D?", ["3", "tres"], segundos=12),
    rapida(QI, "A", 'q = deque(["A"])\nq.append("B")\nq.append("C")\nprint(q.popleft())', 15, _DQ),
    rapida(QI, "C", 'p = ["A"]\np.append("B")\np.append("C")\nprint(p.pop())', 12),
    rapida("5 nodos, todos conectados entre sí: ¿cuántas conexiones?", ["10", "diez"], segundos=20),
    rapida(QI, "3", 'print(sum(f.count("#") for f in ["#.", "##"]))', 15),
]

_METRO_1 = c('''
from collections import defaultdict, deque
g = defaultdict(list)
for _ in range(int(input())):
    a, b = input().split()
    g[a].append(b)
    g[b].append(a)
origen = input()
print(f"Estaciones: {len(g)}")
dist = {origen: 0}
padre = {origen: None}
cola = deque([origen])
while cola:
    n = cola.popleft()
    for v in g[n]:
        if v not in dist:
            dist[v] = dist[n] + 1
            padre[v] = n
            cola.append(v)
print(f"Alcanzables desde {origen}: {len(dist) - 1}")
''')
_METRO_2 = _METRO_1 + "\n" + c('''
destino = input()
if destino in dist:
    print(f"Paradas mínimas: {dist[destino]}")
else:
    print("Sin conexión")
''')
_METRO_3 = _METRO_2 + "\n" + c('''
if destino in dist:
    ruta = []
    n = destino
    while n is not None:
        ruta.append(n)
        n = padre[n]
    print("Ruta: " + " -> ".join(reversed(ruta)))
''')
_RED = "6\nCentro Plaza\nPlaza Parque\nParque Museo\nCentro Estadio\nEstadio Museo\nPuerto Faro\nCentro"
PROYECTO_E20 = proyecto(
    "El metro de la ciudad",
    "La ciudad tiene líneas de metro que unen estaciones de ida y vuelta. Vas a programar el planificador de "
    "viajes: qué estaciones se alcanzan, cuántas paradas hacen falta y qué ruta seguir. Todo con BFS.",
    [
        hito("La red",
             "Pide n y n líneas «Estación1 Estación2», y después la estación de origen. Muestra cuántas estaciones "
             "tiene la red y a cuántas se puede llegar desde el origen:\n\nEstaciones: 7\nAlcanzables desde Centro: 4",
             [(_RED, "Estaciones: 7\nAlcanzables desde Centro: 4"),
              ("1\nA B\nB", "Estaciones: 2\nAlcanzables desde B: 1")],
             _METRO_1, requiere=["popleft"]),
        hito("Paradas mínimas",
             "Pide la estación de destino y muestra la menor cantidad de paradas, o «Sin conexión»:\n\n...\nParadas mínimas: 2",
             [(_RED + "\nMuseo", "Estaciones: 7\nAlcanzables desde Centro: 4\nParadas mínimas: 2"),
              (_RED + "\nFaro", "Estaciones: 7\nAlcanzables desde Centro: 4\nSin conexión")],
             _METRO_2),
        hito("La ruta",
             "Si hay conexión, muestra la ruta. Guarda de qué estación vino cada una (su «padre») y recórrelas "
             "hacia atrás desde el destino:\n\n...\nRuta: Centro -> Estadio -> Museo",
             [(_RED + "\nMuseo", "Estaciones: 7\nAlcanzables desde Centro: 4\nParadas mínimas: 2\n"
                                 "Ruta: Centro -> Estadio -> Museo"),
              (_RED + "\nFaro", "Estaciones: 7\nAlcanzables desde Centro: 4\nSin conexión"),
              (_RED + "\nParque", "Estaciones: 7\nAlcanzables desde Centro: 4\nParadas mínimas: 2\n"
                                  "Ruta: Centro -> Plaza -> Parque")],
             _METRO_3, pista="padre[v] = n cuando BFS descubre v desde n."),
    ])

DESAFIOS_B = [
    # ── Sección 19 ──────────────────────────────────────────────────────
    desafio("d55", 19, "Todas las permutaciones",
            "Pide una palabra con letras distintas y muestra TODAS sus permutaciones en orden alfabético, separadas "
            "por espacios. Genéralas con recursión (sin itertools): cada letra va primero y se combina con las "
            "permutaciones del resto.\n\nEjemplo: abc → abc acb bac bca cab cba",
            [("abc", "abc acb bac bca cab cba"), ("ba", "ab ba"), ("x", "x")],
            "def perm(t):\n    if len(t) <= 1:\n        return [t]\n    r = []\n    for i in range(len(t)):\n"
            "        for p in perm(t[:i] + t[i + 1:]):\n            r.append(t[i] + p)\n    return r\n\n"
            "print(\" \".join(sorted(perm(input()))))", requiere=["def"]),
    desafio("d56", 19, "Búsqueda binaria recursiva",
            "Pide números ordenados en una línea y un número a buscar. Con una función RECURSIVA "
            "binaria(l, x, izq, der) muestra su posición, o -1 si no está.\n\nEjemplo: 1 3 5 7 9 y 7 → 3",
            [("1 3 5 7 9\n7", "3"), ("2 4\n5", "-1"), ("8\n8", "0")],
            "def binaria(l, x, izq, der):\n    if izq > der:\n        return -1\n    m = (izq + der) // 2\n"
            "    if l[m] == x:\n        return m\n    if l[m] < x:\n        return binaria(l, x, m + 1, der)\n"
            "    return binaria(l, x, izq, m - 1)\n\nl = [int(n) for n in input().split()]\n"
            "print(binaria(l, int(input()), 0, len(l) - 1))", requiere=["def binaria"]),
    desafio("d57", 19, "La suma exacta",
            "Pide números en una línea y un objetivo. ¿Se pueden elegir algunos (cada uno una vez como máximo) que "
            "sumen exactamente el objetivo? Muestra Sí o No. Recursión: o usas el primero o no lo usas.\n\n"
            "Ejemplo: 3 34 4 12 5 2 y 9 → Sí (4 + 5)",
            [("3 34 4 12 5 2\n9", "Sí"), ("3 34 4 12 5 2\n30", "No"), ("5\n0", "Sí"), ("5\n3", "No")],
            "def puede(l, obj):\n    if obj == 0:\n        return True\n    if not l or obj < 0:\n        return False\n"
            "    return puede(l[1:], obj - l[0]) or puede(l[1:], obj)\n\nl = [int(x) for x in input().split()]\n"
            "print(\"Sí\" if puede(l, int(input())) else \"No\")", requiere=["def"]),
    # ── Sección 20 ──────────────────────────────────────────────────────
    desafio("d58", 20, "El caballo de ajedrez",
            "Pide dos casillas de ajedrez (como «a1 h8») y muestra la menor cantidad de saltos de caballo para ir de "
            "una a otra. El caballo salta en L: 2 en una dirección y 1 en la otra. Columnas a-h, filas 1-8.\n\n"
            "Ejemplo: a1 b3 → 1",
            [("a1 b3", "1"), ("a1 a1", "0"), ("a1 h8", "6"), ("b1 b2", "3")],
            c('''
            from collections import deque
            a, b = input().split()
            ini = (ord(a[0]) - 97, int(a[1]) - 1)
            fin = (ord(b[0]) - 97, int(b[1]) - 1)
            dist = {ini: 0}
            cola = deque([ini])
            while cola:
                x, y = cola.popleft()
                for dx, dy in [(1, 2), (2, 1), (2, -1), (1, -2), (-1, -2), (-2, -1), (-2, 1), (-1, 2)]:
                    n = (x + dx, y + dy)
                    if 0 <= n[0] < 8 and 0 <= n[1] < 8 and n not in dist:
                        dist[n] = dist[(x, y)] + 1
                        cola.append(n)
            print(dist[fin])
            '''), requiere=["popleft"], pista='ord("a") es 97: ord(columna) - 97 da 0 para a, 1 para b...'),
    desafio("d59", 20, "¿Red conectada?",
            "Pide n y n líneas «A B» (conexiones de ida y vuelta). Muestra «Conectada» si desde cualquier nodo se "
            "puede llegar a todos los demás, o «Desconectada».",
            [("3\nA B\nB C\nD A", "Conectada"), ("2\nA B\nC D", "Desconectada"), ("1\nX Y", "Conectada")],
            c('''
            from collections import defaultdict
            g = defaultdict(list)
            for _ in range(int(input())):
                a, b = input().split()
                g[a].append(b)
                g[b].append(a)
            inicio = next(iter(g))
            vistos = {inicio}
            pila = [inicio]
            while pila:
                for v in g[pila.pop()]:
                    if v not in vistos:
                        vistos.add(v)
                        pila.append(v)
            print("Conectada" if len(vistos) == len(g) else "Desconectada")
            '''), pista="Recorre desde un nodo cualquiera y compara cuántos visitaste con el total."),
    desafio("d60", 20, "El balde de pintura",
            "Pide filas y columnas, el mapa (. vacío, # pared) y una casilla «f c» (desde 0). Pinta con o toda la "
            "región de . conectada a esa casilla (por los 4 lados) y muestra el mapa.\n\n"
            "Ejemplo:\n..#.\n.##.\n#...\ny 0 0 →\noo#.\no##.\n#...",
            [("3 4\n..#.\n.##.\n#...\n0 0", "oo#.\no##.\n#..."), ("2 2\n..\n..\n1 1", "oo\noo"),
             ("1 3\n.#.\n0 2", ".#o")],
            c('''
            filas, cols = map(int, input().split())
            mapa = [list(input()) for _ in range(filas)]
            f, c = map(int, input().split())
            pila = [(f, c)]
            while pila:
                a, b = pila.pop()
                if 0 <= a < filas and 0 <= b < cols and mapa[a][b] == ".":
                    mapa[a][b] = "o"
                    pila += [(a - 1, b), (a + 1, b), (a, b - 1), (a, b + 1)]
            for fila in mapa:
                print("".join(fila))
            ''')),
]

SECCIONES_B = [
    {"id": "e19", "numero": 19, "etapa": 4, "titulo": "Recursión y divide y vencerás", "color": "#7C3AED",
     "descripcion": "Recursión con listas y textos, merge sort, quicksort, Hanói y memoización",
     "lecciones": E19, "examen": EXAMEN_E19, "relampago": RELAMPAGO_E19, "proyecto": PROYECTO_E19,
     "nivel": {"nombre": "Estratega recursivo", "referencia": "Algoritmos de divide y vencerás y memoización",
               "avance": "Etapa 4"}},
    {"id": "e20", "numero": 20, "etapa": 4, "titulo": "Grafos y laberintos", "color": "#DC2626",
     "descripcion": "Cuadrículas, grafos, BFS, caminos más cortos, DFS e islas",
     "lecciones": E20, "examen": EXAMEN_E20, "relampago": RELAMPAGO_E20, "proyecto": PROYECTO_E20,
     "nivel": {"nombre": "Explorador de grafos", "referencia": "Grafos, BFS y DFS (olimpiadas de informática)",
               "avance": "Etapa 4"}},
]
