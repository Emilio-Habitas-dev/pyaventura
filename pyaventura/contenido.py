"""Secciones, etapas, lecciones, ejercicios y exámenes de PyAventura.

Organización:
  ETAPAS (3)       -> cada una entrega un DIPLOMA al aprobar todos sus proyectos.
  SECCIONES (15)   -> 5 por etapa. Cada sección tiene 5 lecciones, un RETO
                      RELÁMPAGO, un PROYECTO final en 3 partes y un examen de salto.
(Nota: dentro del código, la variable `etapa` de una pantalla suele ser una
SECCIÓN; las etapas grandes se llaman `gran_etapa` o vienen de ETAPAS.)

Cada lección dura ~3-5 minutos: 2 tarjetas de teoría y 4-5 ejercicios.
Tipos de paso:
  info      -> tarjeta de teoría (puede traer un ejemplo ejecutable)
  opcion    -> opción múltiple
  escribir  -> respuesta corta (predecir salida o completar un hueco ___)
  programa  -> escribir un programa que se comprueba con pruebas automáticas
`razon=True` marca los problemas de razonamiento (cuentan para su logro).
`es_salida=True` indica que la respuesta correcta es lo que imprime `codigo`
(lo usa herramientas/verificar_contenido.py para comprobar el contenido).
"""
from textwrap import dedent


def c(texto):
    return dedent(texto).strip("\n")


def info(titulo, texto, codigo=None, entrada=""):
    return {"tipo": "info", "titulo": titulo, "texto": texto,
            "codigo": codigo, "entrada": entrada}


def opcion(pregunta, opciones, correcta, explicacion, codigo=None,
           razon=False, es_salida=False, entrada="", opciones_codigo=False):
    return {"tipo": "opcion", "pregunta": pregunta, "opciones": opciones,
            "correcta": correcta, "explicacion": explicacion, "codigo": codigo,
            "razon": razon, "es_salida": es_salida, "entrada": entrada,
            "opciones_codigo": opciones_codigo}


def escribir(pregunta, respuestas, explicacion, codigo=None, razon=False,
             es_salida=False, entrada="", contexto=None):
    """`contexto`: para preguntas cuya respuesta es una expresión de código; la
    respuesta se ejecuta después del contexto y se acepta si da el MISMO
    RESULTADO que la correcta (p. ej. «int(t / 60)» en vez de «t // 60»)."""
    if isinstance(respuestas, str):
        respuestas = [respuestas]
    paso = {"tipo": "escribir", "pregunta": pregunta, "respuestas": respuestas,
            "explicacion": explicacion, "codigo": codigo, "razon": razon,
            "es_salida": es_salida, "entrada": entrada}
    if contexto is not None:
        paso["contexto"] = contexto
    return paso


def programa(enunciado, pruebas, solucion, inicial="", requiere=(), pista=""):
    """pruebas: lista de (entrada, salida_esperada). `requiere`: palabras que
    deben aparecer en el código; "for|while" significa una u otra."""
    return {"tipo": "programa", "enunciado": enunciado,
            "pruebas": [{"entrada": e, "salida": s} for e, s in pruebas],
            "solucion": solucion, "inicial": inicial,
            "requiere": list(requiere), "pista": pista, "razon": False}


TORTUGA = "import turtle\n\nt = turtle.Turtle()\n"


def dibujo(enunciado, solucion, entradas=("",), pista=""):
    """Ejercicio con la tortuga: se aprueba si la FORMA coincide con la de la solución."""
    return {"tipo": "dibujo", "enunciado": enunciado, "solucion": TORTUGA + solucion,
            "entradas": list(entradas), "pista": pista, "inicial": TORTUGA, "razon": False}


def leccion(id_, titulo, pasos, minutos=4):
    return {"id": id_, "titulo": titulo, "minutos": minutos, "pasos": pasos}


def hito(titulo, enunciado, pruebas, solucion, inicial="", requiere=(), pista=""):
    """Una parte de un proyecto: un programa que amplía el de la parte anterior."""
    paso = programa(enunciado, pruebas, solucion, inicial, requiere, pista)
    paso.update(titulo=titulo, razon=True)
    return paso


def proyecto(titulo, historia, hitos):
    return {"titulo": titulo, "historia": historia, "hitos": hitos}


# ──────────────────────────────────────────────────────────────────────────
# ETAPA 1 · Despegue
# ──────────────────────────────────────────────────────────────────────────
E1 = [
    leccion("e1l1", "¡Hola, Python!", [
        info("Tu primera orden",
             "Python es un lenguaje para darle órdenes a la computadora. "
             "La orden print() muestra un mensaje en la pantalla. "
             "El texto siempre va entre comillas.",
             'print("¡Hola, mundo!")'),
        info("Una línea por print",
             "Puedes usar comillas dobles o simples. Cada print() escribe en una "
             "línea nueva. ¡Pulsa «Ejecutar ejemplo» para verlo!",
             c('''
             print('Me llamo Py')
             print("Tengo 10 años")
             ''')),
        opcion("¿Cuál de estas líneas da un error?",
               ["print('Hola')", 'print("Hola\')', 'print("Hola, \'amigo\'")', 'print("¿Hola?")'], 1,
               "Las comillas deben cerrar con el mismo tipo con que abren: \"Hola' abre con dobles y cierra "
               "con simple. Dentro de comillas dobles sí se pueden usar simples, como en \"Hola, 'amigo'\".",
               opciones_codigo=True, razon=True),
        escribir("¿Qué se ve en pantalla?", "3 + 4",
                 "¡Ojo! Está entre comillas, así que es TEXTO. Python lo muestra tal cual, sin sumar.",
                 codigo='print("3 + 4")', razon=True, es_salida=True),
        opcion("¿Cuál de estas líneas está escrita correctamente?",
               ['print(Hola)', 'print("Hola")', 'Print("Hola")', 'print "Hola"'], 1,
               "print va en minúsculas, con paréntesis, y el texto entre comillas.",
               opciones_codigo=True),
        programa("Escribe un programa que muestre exactamente estas dos líneas:\n\n"
                 "Me encanta programar\nPython es genial",
                 [("", "Me encanta programar\nPython es genial")],
                 'print("Me encanta programar")\nprint("Python es genial")',
                 requiere=["print"],
                 pista="Usa dos print(), uno por cada línea. Revisa mayúsculas y espacios."),
    ], minutos=3),

    leccion("e1l2", "Números y operaciones", [
        info("Python calculadora",
             "Los números se escriben SIN comillas. Python sabe sumar (+), restar (-), "
             "multiplicar (*) y dividir (/).",
             c('''
             print(5 + 3)
             print(10 - 4)
             print(6 * 7)
             print(9 / 2)
             ''')),
        info("Operaciones especiales",
             "// divide y se queda solo con la parte entera.\n"
             "% te da el RESTO (lo que sobra) de una división.\n"
             "** es potencia: 2 ** 3 es 2 × 2 × 2.",
             c('''
             print(17 // 5)
             print(17 % 5)
             print(2 ** 3)
             ''')),
        escribir("¿Qué imprime este código?", "42",
                 "6 * 7 = 42. El asterisco * multiplica.",
                 codigo="print(6 * 7)", es_salida=True),
        escribir("¿Qué imprime este código?", "2",
                 "17 entre 5 cabe 3 veces (15) y sobran 2. % da lo que sobra.",
                 codigo="print(17 % 5)", es_salida=True),
        opcion("¿Qué imprime este código?", ["20", "14", "24", "9"], 1,
               "Igual que en matemáticas, primero se multiplica: 3 * 4 = 12, luego 2 + 12 = 14.",
               codigo="print(2 + 3 * 4)", razon=True, es_salida=True),
        escribir("Tienes 23 caramelos y los repartes en partes iguales entre 5 amigos. "
                 "Escribe la operación de Python que dice cuántos caramelos SOBRAN.",
                 ["23 % 5", "23%5", "print(23 % 5)", "print(23%5)"],
                 "23 % 5 da 3: cada amigo recibe 4 caramelos (20) y sobran 3.", razon=True, contexto=""),
        programa("Un paquete trae 12 galletas y hay 150 galletas. Muestra en dos líneas: cuántos paquetes "
                 "COMPLETOS se arman y cuántas galletas quedan sueltas.",
                 [("", "12\n6")],
                 "print(150 // 12)\nprint(150 % 12)",
                 requiere=["//", "%"],
                 pista="// da los paquetes completos y % las galletas que sobran."),
    ]),

    leccion("e1l3", "Variables: cajas con nombre", [
        info("¿Qué es una variable?",
             "Una variable es como una caja con una etiqueta. Guardas un valor con "
             "nombre = valor y luego lo usas escribiendo su nombre (sin comillas).",
             c('''
             edad = 11
             nombre = "Sofía"
             print(nombre)
             print(edad)
             ''')),
        info("Cambiar el contenido",
             "Una variable puede cambiar. Python calcula primero lo de la derecha "
             "del = y lo guarda en la caja de la izquierda.",
             c('''
             puntos = 10
             puntos = puntos + 5
             print(puntos)
             ''')),
        escribir("¿Qué imprime este código?", "12 8",
                 "y = 4 * 2 = 8. Después x = y + x = 8 + 4 = 12; y no cambia.",
                 codigo=c('''
                 x = 4
                 y = x * 2
                 x = y + x
                 print(x, y)
                 '''), es_salida=True),
        opcion("¿Cuál es un nombre de variable VÁLIDO?",
               ["2jugador", "mi puntaje", "mi_puntaje", "print-total"], 2,
               "Los nombres no pueden empezar con número ni tener espacios o guiones. "
               "Usa guion bajo: mi_puntaje.", opciones_codigo=True),
        escribir("Piensa con cuidado: ¿qué imprime?", "5",
                 "Cuando hicimos b = a, b copió el valor 5. Cambiar a después no cambia b.",
                 codigo=c('''
                 a = 5
                 b = a
                 a = 10
                 print(b)
                 '''), razon=True, es_salida=True),
        programa("Crea una variable llamada vidas con el valor 3.\n"
                 "Después súmale 2 (guardando el resultado en vidas) y muéstrala.\n"
                 "Debe aparecer: 5",
                 [("", "5")], "vidas = 3\nvidas = vidas + 2\nprint(vidas)",
                 requiere=["vidas"],
                 pista="vidas = vidas + 2 y luego print(vidas)"),
    ]),

    leccion("e1l4", "Tipos de datos", [
        info("Cada dato tiene un tipo",
             "int → números enteros (7)\nfloat → números con decimales (3.5)\n"
             "str → texto (\"hola\")\nbool → verdadero o falso (True o False)\n"
             "type() te dice el tipo de un dato.",
             c('''
             print(type(7))
             print(type(3.5))
             print(type("hola"))
             print(type(True))
             ''')),
        info("Convertir tipos",
             "Con textos, + los PEGA. Para convertir usa int(), float() o str().",
             c('''
             print("5" + "5")
             print(int("5") + 5)
             print("Nivel " + str(3))
             ''')),
        opcion("¿Qué imprime este código?", ["10", "55", "Error", "5 5"], 1,
               "\"5\" es texto. Sumar textos los une: \"5\" + \"5\" = \"55\".",
               codigo='print("5" + "5")', es_salida=True),
        opcion("¿De qué tipo es el valor 3.0?", ["int", "float", "str", "bool"], 1,
               "Tiene punto decimal, así que es float, aunque termine en .0."),
        opcion("Razona: ¿qué imprime?", ["ja3", "jajaja", "Error", "ja ja ja"], 1,
               "Texto * número repite el texto: \"ja\" * 3 = \"jajaja\".",
               codigo='print("ja" * 3)', razon=True, es_salida=True),
        programa('Ya existen dos TEXTOS: a = "12" y b = "30". Muestra en dos líneas: primero lo que da '
                 "a + b tal como están (textos) y después la suma de los dos números.",
                 [("", "1230\n42")],
                 'a = "12"\nb = "30"\nprint(a + b)\nprint(int(a) + int(b))',
                 inicial='a = "12"\nb = "30"\n', requiere=["int("],
                 pista="Con textos, + los pega. Para sumar, convierte cada uno con int()."),
    ]),

    leccion("e1l5", "Hablar con el usuario: input()", [
        info("Preguntar algo",
             "input() espera a que la persona escriba algo y lo devuelve. "
             "¡Siempre devuelve TEXTO! Para números usa int(input()).",
             c('''
             nombre = input("¿Cómo te llamas? ")
             print("Hola", nombre)
             '''), entrada="Leo"),
        info("Textos con huecos: f-strings",
             "Si pones una f antes de las comillas puedes meter variables entre llaves {}.",
             c('''
             nombre = "Ana"
             edad = 12
             print(f"{nombre} tiene {edad} años")
             ''')),
        escribir("¿Qué imprime este código?", "Hola Luna!",
                 "La f-string reemplaza {nombre} por su valor: Luna.",
                 codigo=c('''
                 nombre = "Luna"
                 print(f"Hola {nombre}!")
                 '''), es_salida=True),
        opcion("La persona escribe 5. ¿Qué línea muestra 10?",
               ["print(input() * 2)", "print(int(input()) * 2)", "print(int(input() * 2))", "print(input() + 5)"], 1,
               "Hay que convertir ANTES de multiplicar. int(input() * 2) primero repite el texto («55») y "
               "después lo convierte: 55. input() + 5 da error (texto + número).",
               opciones_codigo=True, razon=True),
        opcion("La persona escribe 4 y luego 6. ¿Qué imprime?",
               ["10", "46", "Error", "4 6"], 1,
               "a y b son textos, así que + los une: \"4\" + \"6\" = \"46\".",
               codigo=c('''
               a = input()
               b = input()
               print(a + b)
               '''), entrada="4\n6", razon=True, es_salida=True),
        programa("Pide un nombre con input() y saluda así:\n\nHola, Ana!\n\n"
                 "(cambiando Ana por el nombre escrito)",
                 [("Ana", "Hola, Ana!"), ("Leo", "Hola, Leo!")],
                 'nombre = input()\nprint(f"Hola, {nombre}!")', requiere=["input"],
                 pista='Guarda el input en una variable y usa print(f"Hola, {nombre}!")'),
        programa("Pide el PRECIO de un producto y cuánto DINERO tienes (en ese orden). Muestra cuántos "
                 "productos puedes comprar y cuánto dinero te sobra:\n\n"
                 "Compras: 3\nSobra: 2\n\n(para precio 6 y dinero 20)",
                 [("6\n20", "Compras: 3\nSobra: 2"), ("5\n5", "Compras: 1\nSobra: 0"), ("7\n3", "Compras: 0\nSobra: 3")],
                 'p = int(input())\nd = int(input())\nprint(f"Compras: {d // p}")\nprint(f"Sobra: {d % p}")',
                 requiere=["input"],
                 pista="// dice cuántas veces cabe el precio en tu dinero y % lo que sobra."),
    ], minutos=5),
]

# ──────────────────────────────────────────────────────────────────────────
# ETAPA 2 · Decisiones
# ──────────────────────────────────────────────────────────────────────────
E2 = [
    leccion("e2l1", "¿Verdadero o falso?", [
        info("Comparar valores",
             "Las comparaciones dan True (verdadero) o False (falso):\n"
             "==  igual\n!=  distinto\n>  mayor\n<  menor\n>=  mayor o igual\n<=  menor o igual\n"
             "¡Cuidado! = guarda un valor, == compara.",
             c('''
             print(5 > 3)
             print(2 == 3)
             print(4 != 1)
             ''')),
        info("También con textos",
             "Puedes comparar textos. Python distingue mayúsculas de minúsculas.",
             c('''
             print("gato" == "gato")
             print("Gato" == "gato")
             ''')),
        escribir("¿Qué imprime?", "True", "10 >= 10 es verdadero porque 10 es igual a 10.",
                 codigo="print(10 >= 10)", es_salida=True),
        escribir("Razona: ¿qué imprime?", "True",
                 "Primero se compara a == 5 (True) y ese resultado se guarda en b. Un solo = guarda; == compara.",
                 codigo="a = 5\nb = a == 5\nprint(b)", razon=True, es_salida=True),
        escribir("¿Cuántas de estas comparaciones son True?\n\n"
                 '3 < 5      7 == 7.0      "a" == "A"      10 != 10',
                 ["2", "dos"],
                 "3 < 5 ✓, 7 == 7.0 ✓ (mismo valor), \"a\" == \"A\" ✗, 10 != 10 ✗.",
                 razon=True),
        programa("Pide un número y muestra True si es mayor que 100, o False si no.",
                 [("150", "True"), ("100", "False"), ("3", "False")],
                 "n = int(input())\nprint(n > 100)", requiere=[">"],
                 pista="print(n > 100) ya muestra True o False."),
    ], minutos=3),

    leccion("e2l2", "La decisión: if", [
        info("Si pasa algo, haz algo",
             "if ejecuta un bloque SOLO si la condición es True. Termina en dos puntos (:) "
             "y lo de adentro va con 4 espacios de sangría.",
             c('''
             temperatura = 30
             if temperatura > 25:
                 print("¡Hace calor!")
             print("Fin")
             ''')),
        info("La sangría importa",
             "Las líneas con sangría forman el bloque del if. Si la condición es False, "
             "Python se salta ese bloque y sigue con lo que no tiene sangría.",
             c('''
             puntos = 3
             if puntos > 5:
                 print("No se muestra")
             print("Esto sí")
             ''')),
        escribir("¿Qué imprime?", "Juego terminado",
                 "40 > 50 es False, así que se salta el print de adentro.",
                 codigo=c('''
                 puntos = 40
                 if puntos > 50:
                     print("Ganaste")
                 print("Juego terminado")
                 '''), es_salida=True),
        opcion("¿Qué le falta a este código?",
               ["Paréntesis", "Los dos puntos :", "Comillas", "Nada, está bien"], 1,
               "Después de la condición del if siempre van dos puntos.",
               codigo='if x > 3\n    print("hola")'),
        escribir("Completa el hueco para que «puede votar» se muestre SOLO con 18 años o más:", ">",
                 "Con > 17 entran 18, 19, 20... Con >= 17 también entraría alguien de 17.",
                 codigo='for edad in [16, 17, 18, 19]:\n    if edad ___ 17:\n        print(edad, "puede votar")', razon=True),
        opcion("Para los números del 1 al 20, ¿con cuáles se muestra «bingo»?",
               ["3, 8, 13 y 18", "5, 10, 15 y 20", "Solo el 3", "3, 6, 9, 12, 15 y 18"], 0,
               "n % 5 == 3 se cumple cuando al dividir entre 5 sobran 3: 3, 8, 13 y 18.",
               codigo='if n % 5 == 3:\n    print("bingo")', razon=True),
        programa("Pide una nota (número). Si es mayor o igual a 6, muestra: Aprobado\n"
                 "(Si no, no muestres nada.)",
                 [("8", "Aprobado"), ("6", "Aprobado"), ("4", "")],
                 'nota = int(input())\nif nota >= 6:\n    print("Aprobado")',
                 requiere=["if"], pista="Usa >= y no olvides los dos puntos y la sangría."),
    ]),

    leccion("e2l3", "Si no... else", [
        info("Dos caminos",
             "else (si no) se ejecuta cuando la condición del if es False. "
             "Va a la misma altura que el if.",
             c('''
             edad = 9
             if edad >= 12:
                 print("Puedes subir")
             else:
                 print("Todavía no")
             ''')),
        info("Ejemplo clásico: ¿par o impar?",
             "Si el resto de dividir entre 2 es 0, el número es par.",
             c('''
             n = 7
             if n % 2 == 0:
                 print("Par")
             else:
                 print("Impar")
             ''')),
        escribir("¿Qué imprime?", "pequeño", "3 > 5 es False, así que va al else.",
                 codigo=c('''
                 x = 3
                 if x > 5:
                     print("grande")
                 else:
                     print("pequeño")
                 '''), es_salida=True),
        escribir("Razona: ¿qué imprime?", "A",
                 "4 no es > 5, así que x pasa a 8. El segundo if ya ve x = 8, que sí es > 5: imprime A.",
                 codigo='x = 4\nif x > 5:\n    x = x - 5\nelse:\n    x = x * 2\nif x > 5:\n    print("A")\nelse:\n    print("B")',
                 razon=True, es_salida=True),
        escribir("Razona: ¿qué imprime?", "10", "a - b = 6, y 6 > 5 es True: imprime a, que vale 10.",
                 codigo=c('''
                 a = 10
                 b = 4
                 if a - b > 5:
                     print(a)
                 else:
                     print(b)
                 '''), razon=True, es_salida=True),
        programa("Pide un número y muestra Par si es par o Impar si es impar.",
                 [("4", "Par"), ("7", "Impar"), ("0", "Par")],
                 'n = int(input())\nif n % 2 == 0:\n    print("Par")\nelse:\n    print("Impar")',
                 requiere=["else", "%"], pista="n % 2 == 0 significa que n es par."),
    ]),

    leccion("e2l4", "Muchos caminos: elif", [
        info("elif = si no, si...",
             "Con elif puedes revisar varias condiciones en orden. Puedes usar todos los "
             "elif que necesites y un else al final.",
             c('''
             nota = 85
             if nota >= 90:
                 print("Excelente")
             elif nota >= 70:
                 print("Bien")
             else:
                 print("Sigue practicando")
             ''')),
        info("Gana la primera",
             "Python revisa de arriba hacia abajo y entra SOLO en la primera condición "
             "verdadera. Las demás ya no se revisan.", None),
        escribir("¿Qué imprime?", "cero", "0 no es > 0 ni < 0, así que llega al else.",
                 codigo=c('''
                 n = 0
                 if n > 0:
                     print("positivo")
                 elif n < 0:
                     print("negativo")
                 else:
                     print("cero")
                 '''), es_salida=True),
        opcion("Razona: ¿qué imprime?", ["A", "B", "A y B", "C"], 0,
               "95 > 50 es True, así que entra al primer bloque y ya no revisa el elif.",
               codigo=c('''
               x = 95
               if x > 50:
                   print("A")
               elif x > 90:
                   print("B")
               else:
                   print("C")
               '''), razon=True, es_salida=True),
        escribir("Razona: ¿cuántas líneas imprime?", ["2", "dos"],
                 "Son dos decisiones separadas. El primer if imprime «a». En la segunda, n > 10 se cumple e imprime "
                 "«b», y su elif ya no se revisa.",
                 codigo='n = 12\nif n > 5:\n    print("a")\nif n > 10:\n    print("b")\nelif n > 0:\n    print("c")',
                 razon=True),
        programa("Semáforo: pide un color y muestra:\n"
                 "rojo → Alto\namarillo → Precaución\nverde → Avanza\n"
                 "cualquier otro → Color desconocido",
                 [("rojo", "Alto"), ("amarillo", "Precaución"), ("verde", "Avanza"),
                  ("azul", "Color desconocido")],
                 c('''
                 color = input()
                 if color == "rojo":
                     print("Alto")
                 elif color == "amarillo":
                     print("Precaución")
                 elif color == "verde":
                     print("Avanza")
                 else:
                     print("Color desconocido")
                 '''), requiere=["elif"]),
    ], minutos=5),

    leccion("e2l5", "and, or, not", [
        info("Unir condiciones",
             "and → las dos deben ser True.\nor → basta con que una sea True.\n"
             "not → da la vuelta: True pasa a False y al revés.",
             c('''
             print(True and False)
             print(True or False)
             print(not True)
             ''')),
        info("En la vida real",
             "Por ejemplo, para saber si alguien tiene entre 10 y 15 años:",
             c('''
             edad = 12
             if edad >= 10 and edad <= 15:
                 print("Entre 10 y 15")
             ''')),
        escribir("¿Qué imprime?", "True False",
                 "7 > 5 y 7 < 10 son verdaderas: True. 7 < 5 y 7 > 10 son falsas, y or necesita al menos una: False.",
                 codigo="x = 7\nprint(x > 5 and x < 10, x < 5 or x > 10)", es_salida=True),
        escribir("¿Qué imprime?", "True", "3 > 5 es False, y not False es True.",
                 codigo="print(not (3 > 5))", es_salida=True),
        opcion("Para entrar al juego necesitas tener boleto Y ser mayor de 8 años, "
               "O venir con un adulto. ¿Qué condición es correcta?",
               ["(boleto and edad > 8) or adulto", "boleto and (edad > 8 or adulto)",
                "boleto or edad > 8 or adulto", "not boleto and adulto"], 0,
               "Los paréntesis agrupan «boleto y mayor de 8»; con un adulto basta por sí solo.",
               razon=True, opciones_codigo=True),
        programa("Pide una edad. Si está entre 13 y 17 (incluidos) muestra Adolescente;\n"
                 "si no, muestra No adolescente.",
                 [("13", "Adolescente"), ("17", "Adolescente"), ("12", "No adolescente"),
                  ("18", "No adolescente")],
                 c('''
                 edad = int(input())
                 if edad >= 13 and edad <= 17:
                     print("Adolescente")
                 else:
                     print("No adolescente")
                 '''), requiere=["and"]),
    ]),
]

# ──────────────────────────────────────────────────────────────────────────
# ETAPA 3 · Bucles
# ──────────────────────────────────────────────────────────────────────────
E3 = [
    leccion("e3l1", "Repetir con while", [
        info("Mientras... repite",
             "while repite su bloque MIENTRAS la condición sea True.",
             c('''
             contador = 1
             while contador <= 3:
                 print(contador)
                 contador += 1
             ''')),
        info("Cuidado con los bucles infinitos",
             "contador += 1 es lo mismo que contador = contador + 1. "
             "Si la condición nunca se vuelve False, el bucle no termina jamás.", None),
        escribir("¿Cuántas líneas imprime en total?", ["4", "cuatro"],
                 "Imprime 3, 2, 1 y luego «¡Despegue!»: 4 líneas.",
                 codigo=c('''
                 n = 3
                 while n > 0:
                     print(n)
                     n = n - 1
                 print("¡Despegue!")
                 ''')),
        opcion("¿Cuál de estos bucles NUNCA termina?",
               ["x = 1\nwhile x < 5:\n    x = x + 1",
                "x = 1\nwhile x < 5:\n    print(x)",
                "x = 10\nwhile x < 5:\n    print(x)"], 1,
               "En el que solo tiene print(x), x nunca cambia: x < 5 siempre es True.",
               opciones_codigo=True),
        escribir("Razona: ¿qué imprime?", "64",
                 "x va: 1, 2, 4, 8, 16, 32, 64. Con 64 la condición x < 50 ya es False.",
                 codigo=c('''
                 x = 1
                 while x < 50:
                     x = x * 2
                 print(x)
                 '''), razon=True, es_salida=True),
        programa("Usa while para mostrar los números pares del 2 al 10, uno por línea.",
                 [("", "2\n4\n6\n8\n10")],
                 "n = 2\nwhile n <= 10:\n    print(n)\n    n += 2",
                 requiere=["while"], pista="Empieza en 2 y súmale 2 en cada vuelta."),
    ]),

    leccion("e3l2", "for y range()", [
        info("Repetir un número de veces",
             "for i in range(5) repite 5 veces. i toma los valores 0, 1, 2, 3, 4 "
             "(¡empieza en 0 y no llega al 5!).",
             c('''
             for i in range(5):
                 print("Vuelta", i)
             ''')),
        info("range con inicio, fin y paso",
             "range(inicio, fin, paso): empieza en inicio, avanza de paso en paso y se detiene "
             "ANTES de llegar a fin.",
             c('''
             for i in range(1, 10, 3):
                 print(i)
             ''')),
        opcion("¿Qué números genera range(10, 2, -3)?",
               ["10, 7, 4", "10, 7, 4, 1", "2, 5, 8", "10, 7"], 0,
               "Empieza en 10 y resta 3: 10, 7, 4. El siguiente sería 1, que ya pasó el 2.", razon=True),
        escribir("¿Cuántas veces se ejecuta print?", ["5", "cinco"],
                 "i toma los valores 2, 4, 6, 8 y 10: son 5 vueltas.",
                 codigo="for i in range(2, 12, 2):\n    print(i)", razon=True),
        escribir("for también recorre textos letra por letra. ¿Qué imprime la ÚLTIMA línea?",
                 "ll", "Las letras son s, o, l. La última es l, y \"l\" * 2 = \"ll\".",
                 codigo='for letra in "sol":\n    print(letra * 2)'),
        programa("Pide un número n y muestra su tabla de multiplicar del 1 al 5 así:\n\n"
                 "3 x 1 = 3\n3 x 2 = 6\n...\n3 x 5 = 15",
                 [("3", "3 x 1 = 3\n3 x 2 = 6\n3 x 3 = 9\n3 x 4 = 12\n3 x 5 = 15"),
                  ("7", "7 x 1 = 7\n7 x 2 = 14\n7 x 3 = 21\n7 x 4 = 28\n7 x 5 = 35")],
                 'n = int(input())\nfor i in range(1, 6):\n    print(f"{n} x {i} = {n * i}")',
                 requiere=["for"], pista='range(1, 6) y print(f"{n} x {i} = {n * i}")'),
    ], minutos=5),

    leccion("e3l3", "Contadores y acumuladores", [
        info("Acumular: ir sumando",
             "Empieza una variable en 0 ANTES del bucle y en cada vuelta súmale algo.",
             c('''
             suma = 0
             for i in range(1, 4):
                 suma += i
             print(suma)
             ''')),
        info("Contar: ¿cuántos cumplen?",
             "Un contador suma 1 cada vez que algo se cumple.",
             c('''
             pares = 0
             for n in range(1, 11):
                 if n % 2 == 0:
                     pares += 1
             print(pares)
             ''')),
        escribir("¿Qué imprime?", "10", "1 + 2 + 3 + 4 = 10 (range(1, 5) no incluye el 5).",
                 codigo=c('''
                 total = 0
                 for i in range(1, 5):
                     total += i
                 print(total)
                 '''), es_salida=True),
        escribir("Razona: ¿qué imprime?", "6",
                 "Cuenta los múltiplos de 3 del 1 al 20: 3, 6, 9, 12, 15, 18.",
                 codigo=c('''
                 c = 0
                 for n in range(1, 21):
                     if n % 3 == 0:
                         c += 1
                 print(c)
                 '''), razon=True, es_salida=True),
        escribir("Razona: ¿qué imprime?", "9",
                 "total vuelve a 0 en CADA vuelta, así que solo queda el último número. Por eso el acumulador se "
                 "crea antes del bucle.",
                 codigo="for n in [4, 6, 9]:\n    total = 0\n    total += n\nprint(total)", razon=True, es_salida=True),
        programa("Pide un número n y muestra la suma de todos los números del 1 al n (solo el resultado).\n\n"
                 "Ejemplo: si escriben 5, debe aparecer 15 (porque 1 + 2 + 3 + 4 + 5 = 15)",
                 [("5", "15"), ("10", "55"), ("1", "1")],
                 "n = int(input())\nsuma = 0\nfor i in range(1, n + 1):\n    suma += i\nprint(suma)",
                 requiere=["for|while"], pista="range(1, n + 1) incluye el n."),
    ]),

    leccion("e3l4", "break y continue", [
        info("break: ¡salir ya!",
             "break termina el bucle inmediatamente.",
             c('''
             for i in range(10):
                 if i == 4:
                     break
                 print(i)
             ''')),
        info("continue: saltar esta vuelta",
             "continue salta al principio de la siguiente vuelta, sin hacer lo que queda.",
             c('''
             for i in range(1, 6):
                 if i == 3:
                     continue
                 print(i)
             ''')),
        escribir("¿Cuántos números imprime?", ["4", "cuatro"],
                 "Imprime 1, 2, 4 y 5. El 3 se salta por el continue.",
                 codigo=c('''
                 for i in range(1, 6):
                     if i == 3:
                         continue
                     print(i)
                 ''')),
        escribir("Razona: ¿qué imprime?", "15",
                 "n va 5, 10, 15. Cuando vale 15 (> 12) se ejecuta break.",
                 codigo=c('''
                 n = 0
                 while True:
                     n += 5
                     if n > 12:
                         break
                 print(n)
                 '''), razon=True, es_salida=True),
        escribir("Razona: ¿qué imprime?", "4",
                 "Se suma el 1; el 2 se salta con continue; se suma el 3; al llegar al 4 el break termina: 1 + 3 = 4.",
                 codigo="s = 0\nfor i in range(1, 10):\n    if i % 4 == 0:\n        break\n    if i % 2 == 0:\n        continue\n    s += i\nprint(s)",
                 razon=True, es_salida=True),
        programa("Pide números uno por uno (un input por número) y ve sumándolos.\n"
                 "Cuando la persona escriba 0, deja de pedir y muestra la suma (solo el número).\n\n"
                 "Ejemplo: si escriben 4, 6 y 0, debe aparecer: 10",
                 [("4\n6\n0", "10"), ("0", "0"), ("1\n2\n3\n0", "6")],
                 c('''
                 suma = 0
                 while True:
                     n = int(input())
                     if n == 0:
                         break
                     suma += n
                 print(suma)
                 '''), requiere=["while"],
                 pista="while True: lee un número; si es 0 usa break; si no, súmalo."),
    ]),

    leccion("e3l5", "Bucles dentro de bucles", [
        info("Bucles anidados",
             "Un bucle puede ir dentro de otro. Por cada vuelta del de afuera, "
             "el de adentro da TODAS sus vueltas. print(..., end=\"\") no salta de línea.",
             c('''
             for fila in range(3):
                 for col in range(4):
                     print("*", end="")
                 print()
             ''')),
        info("Dibujar con texto",
             "Multiplicar un texto también ayuda a dibujar figuras.",
             c('''
             for i in range(1, 4):
                 print("#" * i)
             ''')),
        escribir("¿Cuántas veces se imprime «hola»?", ["12", "doce"],
                 "3 vueltas de afuera × 4 de adentro = 12.",
                 codigo=c('''
                 for a in range(3):
                     for b in range(4):
                         print("hola")
                 '''), razon=True),
        opcion("¿Qué imprime este código?",
               ["*\n**\n***", "***\n**\n*", "***\n***\n***", "*\n*\n*"], 0,
               "En la vuelta i imprime i asteriscos: 1, 2 y 3.",
               codigo='for i in range(1, 4):\n    print("*" * i)',
               es_salida=True, opciones_codigo=True),
        escribir("Un bucle de 5 vueltas tiene dentro otro bucle de n vueltas. "
                 "En total se imprimieron 35 mensajes. ¿Cuánto vale n?", ["7", "siete"],
                 "5 × n = 35, entonces n = 7.", razon=True),
        programa("Pide un número n y dibuja un cuadrado de n × n con el símbolo #.\n"
                 "Para 3:\n\n###\n###\n###",
                 [("3", "###\n###\n###"), ("1", "#"), ("4", "####\n####\n####\n####")],
                 'n = int(input())\nfor i in range(n):\n    print("#" * n)',
                 requiere=["for"], pista='Un for de n vueltas que imprima "#" * n.'),
    ]),
]

# ──────────────────────────────────────────────────────────────────────────
# ETAPA 4 · Listas y textos
# ──────────────────────────────────────────────────────────────────────────
E4 = [
    leccion("e4l1", "Listas: muchas cosas juntas", [
        info("Crear una lista",
             "Una lista guarda varios valores entre corchetes [ ]. Cada uno tiene una posición "
             "(índice) que EMPIEZA EN 0. El índice -1 es el último.",
             c('''
             frutas = ["manzana", "pera", "uva"]
             print(frutas[0])
             print(frutas[-1])
             ''')),
        info("Cambiar y medir",
             "Puedes cambiar un elemento por su posición, y len() te dice cuántos hay.",
             c('''
             frutas = ["manzana", "pera", "uva"]
             frutas[1] = "kiwi"
             print(frutas)
             print(len(frutas))
             ''')),
        escribir("¿Qué imprime?", "verde", "El índice 1 es el SEGUNDO elemento.",
                 codigo='colores = ["rojo", "verde", "azul"]\nprint(colores[1])', es_salida=True),
        escribir("¿Qué imprime?", "8",
                 "len(nums) es 4, así que nums[3] es el último (16). 16 - 8 = 8.",
                 codigo="nums = [4, 8, 15, 16]\nprint(nums[len(nums) - 1] - nums[1])", es_salida=True),
        escribir("Razona: ¿qué imprime?", "40", "x[-2] es 30 (penúltimo) y x[0] es 10: 30 + 10 = 40.",
                 codigo="x = [10, 20, 30, 40]\nprint(x[-2] + x[0])", razon=True, es_salida=True),
        opcion("Una lista tiene 3 elementos. ¿Qué pasa si pides lista[3]?",
               ["Devuelve el tercero", "Devuelve el primero", "Da un error IndexError", "Devuelve 0"], 2,
               "Con 3 elementos los índices válidos son 0, 1 y 2. El 3 no existe."),
        programa('Ya existe la lista animales = ["perro", "gato", "loro", "pez"].\n'
                 "Muestra el primer y el último animal, cada uno en su línea.",
                 [("", "perro\npez")],
                 'animales = ["perro", "gato", "loro", "pez"]\nprint(animales[0])\nprint(animales[-1])',
                 inicial='animales = ["perro", "gato", "loro", "pez"]\n', requiere=["animales["]),
    ]),

    leccion("e4l2", "Agregar, quitar y recorrer", [
        info("Listas que cambian",
             "append() agrega al final, remove() quita un valor y "
             "in pregunta si algo está en la lista.",
             c('''
             mochila = ["lápiz"]
             mochila.append("libro")
             mochila.append("regla")
             mochila.remove("lápiz")
             print(mochila)
             print("libro" in mochila)
             ''')),
        info("Recorrer una lista",
             "for puede pasar por cada elemento de la lista, uno por uno.",
             c('''
             for amigo in ["Ana", "Leo", "Mia"]:
                 print("Hola", amigo)
             ''')),
        escribir("Razona: ¿qué imprime? (escríbelo como lo mostraría Python)", ["[5, 3, 2, 7]", "[5,3,2,7]"],
                 "len(l) era 2, así que se agrega un 2. Después l[-1] + l[0] = 2 + 5 = 7.",
                 codigo="l = [5, 3]\nl.append(len(l))\nl.append(l[-1] + l[0])\nprint(l)", razon=True, es_salida=True),
        escribir("¿Qué imprime? (escríbelo como lo mostraría Python)", ["['a', 'c']", "['a','c']"],
                 "remove quitó la \"b\". Python muestra las listas con corchetes y comillas simples.",
                 codigo='m = ["a", "b", "c"]\nm.remove("b")\nprint(m)', es_salida=True),
        opcion("notas = [7, 9, 5, 10]. ¿Qué código cuenta cuántas notas son mayores que 6?",
               ["c = 0\nfor n in notas:\n    if n > 6:\n        c += 1",
                "c = 0\nfor n in notas:\n    c += n",
                "c = len(notas)",
                "c = 0\nfor n in notas:\n    if n > 6:\n        c = n"], 0,
               "Un contador que suma 1 solo cuando la nota es mayor que 6. El resultado sería 3.",
               razon=True, opciones_codigo=True),
        programa("Crea una lista vacía. Pide 3 palabras con input(), agrégalas con append "
                 "y al final muestra la lista con print(lista).\n\n"
                 "Ejemplo: si escriben sol, luna y mar, debe aparecer:\n['sol', 'luna', 'mar']",
                 [("sol\nluna\nmar", "['sol', 'luna', 'mar']"), ("a\nb\nc", "['a', 'b', 'c']")],
                 "lista = []\nfor i in range(3):\n    lista.append(input())\nprint(lista)",
                 requiere=["append"], pista="lista = [] y luego lista.append(input()) tres veces."),
    ]),

    leccion("e4l3", "Cadenas de texto", [
        info("Un texto es una fila de letras",
             "Cada letra tiene un índice, igual que en las listas. Con [inicio:fin] "
             "cortas un pedazo (el fin no se incluye).",
             c('''
             s = "python"
             print(s[0])
             print(s[0:3])
             print(len(s))
             ''')),
        info("Mayúsculas y minúsculas",
             "upper() pasa a mayúsculas y lower() a minúsculas.",
             c('''
             print("Hola".upper())
             print("HOLA".lower())
             ''')),
        escribir("¿Qué imprime?", "yn",
                 "palabra[1] es la segunda letra (y) y palabra[-1] la última (n).",
                 codigo='palabra = "python"\nprint(palabra[1] + palabra[-1])', es_salida=True),
        escribir("¿Qué imprime?", "pro", "[0:3] toma los índices 0, 1 y 2.",
                 codigo='s = "programar"\nprint(s[0:3])', es_salida=True),
        escribir("Razona: ¿qué imprime?", "4",
                 "t[2:6] es \"nosa\" (índices 2, 3, 4 y 5): tiene 4 letras.",
                 codigo='t = "dinosaurio"\nprint(len(t[2:6]))', razon=True, es_salida=True),
        opcion("Razona: ¿qué imprime?", ["mundo", "Mundo", " mundo", "MUNDO"], 0,
               "lower() da «hola mundo». El índice 4 es el espacio, así que desde el 5 queda «mundo».",
               codigo='print("Hola Mundo".lower()[5:])', razon=True, es_salida=True),
        programa("Pide una palabra y muestra en dos líneas:\n"
                 "1) su primera letra en MAYÚSCULA\n2) cuántas letras tiene\n\n"
                 "Para gato:\nG\n4",
                 [("gato", "G\n4"), ("python", "P\n6")],
                 "p = input()\nprint(p[0].upper())\nprint(len(p))",
                 requiere=["upper", "len"]),
    ]),

    leccion("e4l4", "Trucos con textos", [
        info("Separar y unir",
             "split() corta un texto en una lista de palabras. "
             "\"-\".join(lista) las une con lo que pongas entre comillas.",
             c('''
             frase = "me gusta python"
             palabras = frase.split()
             print(palabras)
             print("-".join(palabras))
             ''')),
        info("Buscar y reemplazar",
             "in pregunta si un texto está dentro de otro. replace() cambia un texto por otro.",
             c('''
             print("sol" in "girasol")
             print("perro".replace("p", "b"))
             ''')),
        escribir("¿Qué imprime?", "True False",
                 "«casa» contiene «asa» (c-ASA). Pero «Casa» empieza con C mayúscula, así que «ca» no está.",
                 codigo='print("asa" in "casa", "ca" in "Casa")', es_salida=True),
        escribir("¿Qué imprime?", "3", "split() crea [\"uno\", \"dos\", \"tres\"]: 3 palabras.",
                 codigo='print(len("uno dos tres".split()))', es_salida=True),
        escribir("Razona: ¿qué imprime?", "bonono", "Cambia todas las a por o.",
                 codigo='s = "banana"\nprint(s.replace("a", "o"))', razon=True, es_salida=True),
        opcion("¿Qué imprime?", ["123", "1-2-3", "1 2 3", "['1', '2', '3']"], 1,
               "join pone el guion ENTRE cada elemento.",
               codigo='print("-".join(["1", "2", "3"]))', es_salida=True),
        programa("Pide una frase y muestra cuántas palabras tiene (solo el número).\n\n"
                 "Ejemplo: si escriben «hola mundo», debe aparecer: 2",
                 [("hola mundo", "2"), ("me gusta mucho programar", "4"), ("python", "1")],
                 "print(len(input().split()))", requiere=["split"]),
    ], minutos=3),

    leccion("e4l5", "Superpoderes de las listas", [
        info("Funciones útiles",
             "sum() suma todo, max() da el mayor, min() el menor y sorted() ordena.",
             c('''
             n = [5, 1, 4]
             print(sum(n), max(n), min(n))
             print(sorted(n))
             ''')),
        info("Dar la vuelta",
             "[::-1] invierte una lista o un texto.",
             c('''
             print("roma"[::-1])
             print([1, 2, 3][::-1])
             ''')),
        escribir("¿Qué imprime?", "16",
                 "La suma es 30; se le quitan la nota mayor (10) y la menor (4): 16.",
                 codigo="notas = [7, 10, 4, 9]\nprint(sum(notas) - max(notas) - min(notas))", es_salida=True),
        escribir("¿Qué imprime?", ["[8, 11]", "[8,11]"],
                 "Ordenada queda [3, 8, 11, 15]; [1:3] toma los índices 1 y 2.",
                 codigo="print(sorted([15, 3, 8, 11])[1:3])", es_salida=True),
        escribir("Razona: ¿qué imprime?", "5", "sum = 20, len = 4, y 20 // 4 = 5 (el promedio).",
                 codigo="p = [2, 4, 6, 8]\nprint(sum(p) // len(p))", razon=True, es_salida=True),
        opcion("Un palíndromo se lee igual al revés (como «oso»). "
               "¿Qué condición dice si la palabra p es palíndromo?",
               ["p == p[::-1]", "p == p.upper()", "p[0] == p[1]", "len(p) % 2 == 0"], 0,
               "Si la palabra es igual a sí misma invertida, es palíndromo.",
               razon=True, opciones_codigo=True),
        programa("Pide 4 números (un input por número), guárdalos en una lista y muestra el mayor y el "
                 "menor así:\n\nMayor: 9\nMenor: 1\n\n(Ejemplo para 3, 9, 1 y 5)",
                 [("3\n9\n1\n5", "Mayor: 9\nMenor: 1"), ("7\n7\n2\n10", "Mayor: 10\nMenor: 2")],
                 c('''
                 nums = []
                 for i in range(4):
                     nums.append(int(input()))
                 print(f"Mayor: {max(nums)}")
                 print(f"Menor: {min(nums)}")
                 '''), requiere=["max", "min"]),
    ]),
]

# ──────────────────────────────────────────────────────────────────────────
# ETAPA 5 · Funciones y diccionarios
# ──────────────────────────────────────────────────────────────────────────
E5 = [
    leccion("e5l1", "Tus propias órdenes: def", [
        info("Crear una función",
             "Con def creas tu propia orden. El código de adentro solo se ejecuta "
             "cuando LLAMAS a la función por su nombre.",
             c('''
             def saludar():
                 print("¡Hola!")
                 print("¿Listo para programar?")

             saludar()
             saludar()
             ''')),
        info("¿Para qué sirven?",
             "Escribes algo una vez y lo usas muchas veces. Además, el programa queda "
             "más ordenado. La función debe definirse ANTES de llamarla.", None),
        escribir("¿Cuántas líneas imprime?", ["4", "cuatro"],
                 "Una llamada antes del for y tres dentro del for: 4.",
                 codigo='def grito():\n    print("¡Yuju!")\n\ngrito()\nfor i in range(3):\n    grito()'),
        escribir("Razona: ¿cuántas líneas imprime?", ["1", "una"],
                 "Sin paréntesis la función NO se llama: saludo solo nombra la función. Solo se imprime «inicio».",
                 codigo='def saludo():\n    print("hola")\n    print("chau")\n\nprint("inicio")\nsaludo',
                 razon=True),
        escribir("Razona: ¿qué número se imprime PRIMERO?", "2",
                 "Se llama a b(), que imprime 2 y después llama a a(), que imprime 1.",
                 codigo=c('''
                 def a():
                     print("1")

                 def b():
                     print("2")
                     a()

                 b()
                 '''), razon=True),
        programa("Define una función llamada estrella que imprima *** y llámala 2 veces.",
                 [("", "***\n***")],
                 'def estrella():\n    print("***")\n\nestrella()\nestrella()',
                 requiere=["def estrella"]),
    ], minutos=3),

    leccion("e5l2", "Parámetros y return", [
        info("Darle datos a una función",
             "Los parámetros son datos que la función recibe. return DEVUELVE un resultado "
             "para que lo uses donde quieras.",
             c('''
             def doble(n):
                 return n * 2

             print(doble(5))
             x = doble(10) + 1
             print(x)
             ''')),
        info("Varios parámetros",
             "Se separan con comas, en el mismo orden en que se llaman.",
             c('''
             def presentar(nombre, edad):
                 return f"{nombre} tiene {edad} años"

             print(presentar("Leo", 11))
             ''')),
        escribir("¿Qué imprime?", "8",
                 "doble_menos(5, 3) = 10 - 3 = 7 y doble_menos(3, 5) = 6 - 5 = 1. El orden de los argumentos importa.",
                 codigo="def doble_menos(a, b):\n    return a * 2 - b\n\nprint(doble_menos(5, 3) + doble_menos(3, 5))",
                 es_salida=True),
        escribir("Razona: ¿qué imprime?", "8", "f(2) = 2*2 - 1 = 3. Luego f(3) = 3*3 - 1 = 8.",
                 codigo="def f(x):\n    return x * x - 1\n\nprint(f(f(2)))", razon=True, es_salida=True),
        escribir("Razona: este código imprime dos líneas. ¿Qué dice la SEGUNDA?", "None",
                 "f imprime 6, pero no tiene return: devuelve None, y eso es lo que se guarda en r.",
                 codigo="def f(x):\n    print(x * 2)\n\nr = f(3)\nprint(r)", razon=True),
        programa("Crea una función area_rectangulo(base, altura) que DEVUELVA el área (base × altura).\n"
                 "Luego pide con input() primero la base y después la altura, y muestra el área (solo el número).\n\n"
                 "Ejemplo: base 3 y altura 4 → debe aparecer: 12",
                 [("3\n4", "12"), ("5\n5", "25")],
                 c('''
                 def area_rectangulo(base, altura):
                     return base * altura

                 b = int(input())
                 h = int(input())
                 print(area_rectangulo(b, h))
                 '''), requiere=["def area_rectangulo", "return"]),
    ]),

    leccion("e5l3", "Diccionarios", [
        info("Clave y valor",
             "Un diccionario guarda pares clave: valor entre llaves { }. "
             "Buscas el valor usando la clave, como en un diccionario de verdad.",
             c('''
             edades = {"Ana": 12, "Leo": 11}
             print(edades["Ana"])
             ''')),
        info("Agregar y cambiar",
             "Si la clave no existe, se agrega; si existe, se cambia su valor.",
             c('''
             edades = {"Ana": 12}
             edades["Mia"] = 13
             edades["Ana"] = 13
             print(edades)
             print("Leo" in edades)
             ''')),
        escribir("Razona: ¿qué imprime?", "3",
                 "verde se calculó cuando rojo valía 1: 1 + 2 = 3. Cambiar rojo después no cambia verde.",
                 codigo='d = {"rojo": 1, "azul": 2}\nd["verde"] = d["rojo"] + d["azul"]\nd["rojo"] = 10\nprint(d["verde"])',
                 razon=True, es_salida=True),
        escribir("¿Qué imprime?", "6",
                 "escudos vale 2 × 2 = 4, y espadas pasa de 2 a 2 + 4 = 6.",
                 codigo='inv = {"espadas": 2}\ninv["escudos"] = inv["espadas"] * 2\ninv["espadas"] += inv["escudos"]\nprint(inv["espadas"])',
                 es_salida=True),
        opcion("¿Qué imprime?", ["3 5", "4 5", "3 1", "2 5"], 0,
               'd["a"] = 5 CAMBIA un valor (la clave ya existía). d["c"] = 1 agrega una clave nueva: quedan 3.',
               codigo='d = {"a": 1, "b": 2}\nd["a"] = 5\nd["c"] = 1\nprint(len(d), d["a"])', razon=True, es_salida=True),
        programa('Ya existe precios = {"pan": 2, "leche": 3, "huevos": 5}.\n'
                 "Pide el nombre de un producto y muestra su precio (solo el número).\n\n"
                 "Ejemplo: si escriben pan, debe aparecer: 2",
                 [("pan", "2"), ("huevos", "5"), ("leche", "3")],
                 'precios = {"pan": 2, "leche": 3, "huevos": 5}\nprint(precios[input()])',
                 inicial='precios = {"pan": 2, "leche": 3, "huevos": 5}\n', requiere=["precios["]),
    ], minutos=3),

    leccion("e5l4", "Recorrer diccionarios", [
        info("Recorrer clave y valor",
             ".items() da cada pareja (clave, valor). .values() solo los valores.",
             c('''
             puntos = {"Ana": 7, "Leo": 9}
             for nombre, p in puntos.items():
                 print(nombre, "tiene", p)
             ''')),
        info("Buscar sin errores con get",
             "d.get(clave, defecto) devuelve el defecto si la clave no existe, en vez de dar error.",
             c('''
             d = {"x": 5}
             print(d.get("x", 0))
             print(d.get("z", 0))
             ''')),
        escribir("¿Qué imprime?", "6", "Suma los valores 1 + 2 + 3.",
                 codigo=c('''
                 d = {"a": 1, "b": 2, "c": 3}
                 total = 0
                 for v in d.values():
                     total += v
                 print(total)
                 '''), es_salida=True),
        escribir("¿Qué imprime?", "15",
                 'd.get("x", 0) encuentra la clave: 5. "y" no existe, así que usa el defecto 10: 5 + 10 = 15.',
                 codigo='d = {"x": 5}\nprint(d.get("x", 0) + d.get("y", 10))', es_salida=True),
        escribir("Razona: este código cuenta letras. ¿Qué imprime?", "2",
                 "En \"ojo\" la letra o aparece 2 veces.",
                 codigo=c('''
                 cuenta = {}
                 for letra in "ojo":
                     cuenta[letra] = cuenta.get(letra, 0) + 1
                 print(cuenta["o"])
                 '''), razon=True, es_salida=True),
        programa('Ya existe puntos = {"Ana": 7, "Leo": 9, "Mia": 8}.\n'
                 "Muestra cada nombre con sus puntos así:\n\nAna: 7\nLeo: 9\nMia: 8",
                 [("", "Ana: 7\nLeo: 9\nMia: 8")],
                 'puntos = {"Ana": 7, "Leo": 9, "Mia": 8}\nfor n, p in puntos.items():\n    print(f"{n}: {p}")',
                 inicial='puntos = {"Ana": 7, "Leo": 9, "Mia": 8}\n', requiere=["for"]),
    ]),

    leccion("e5l5", "Cuando algo sale mal: try/except", [
        info("Los errores pasan",
             "Si conviertes un texto que no es número, Python lanza un ValueError "
             "y el programa se detiene.", 'n = int("hola")'),
        info("Atrapar errores",
             "Con try intentas algo; si falla, se ejecuta except en lugar de detenerse.",
             c('''
             try:
                 n = int(input())
                 print(n * 2)
             except ValueError:
                 print("Eso no es un número")
             '''), entrada="perro"),
        opcion("¿Cuál de estas líneas NO da error?",
               ['int("3.0")', 'int(" 7 ")', 'int("siete")', 'int("7a")'], 1,
               "int() acepta espacios en los bordes, pero no letras ni punto decimal.",
               opciones_codigo=True, razon=True),
        escribir("¿Qué imprime?", "No se puede", "Dividir entre cero lanza ZeroDivisionError y se atrapa.",
                 codigo=c('''
                 try:
                     print(10 / 0)
                 except ZeroDivisionError:
                     print("No se puede")
                 '''), es_salida=True),
        escribir("Razona: ¿qué imprime?", "8", "\"7\" sí se puede convertir, así que no hay error: 7 + 1 = 8.",
                 codigo=c('''
                 try:
                     x = int("7")
                     print(x + 1)
                 except ValueError:
                     print("error")
                 '''), razon=True, es_salida=True),
        programa("Pide un número. Si escriben algo que no es número (por ejemplo «hola») muestra:\n"
                 "Eso no es un número\nSi es número, muestra su triple (solo el número).\n\n"
                 "Ejemplo: si escriben 4, debe aparecer: 12",
                 [("4", "12"), ("hola", "Eso no es un número"), ("0", "0")],
                 c('''
                 try:
                     n = int(input())
                     print(n * 3)
                 except ValueError:
                     print("Eso no es un número")
                 '''), requiere=["try", "except"]),
    ]),
]

# ──────────────────────────────────────────────────────────────────────────
# ETAPA 6 · NumPy (necesita la librería numpy; la app ofrece instalarla)
# ──────────────────────────────────────────────────────────────────────────
NP = "import numpy as np\n"

E6 = [
    leccion("e6l1", "NumPy: superlistas de números", [
        info("¿Qué es NumPy?",
             "NumPy es una librería: una caja de herramientas extra para trabajar con MUCHOS "
             "números a la vez. La usan científicos, ingenieros y videojuegos. Se importa con "
             "import numpy as np, y sus listas especiales se llaman arrays.",
             c('''
             import numpy as np
             a = np.array([1, 2, 3])
             print(a)
             ''')),
        info("Operar con todo a la vez",
             "Con un array, una operación se aplica a CADA número. Con una lista normal, "
             "* 2 la repite. (Los arrays se muestran sin comas.)",
             c('''
             import numpy as np
             lista = [1, 2, 3]
             a = np.array([1, 2, 3])
             print(lista * 2)
             print(a * 2)
             ''')),
        escribir("¿Qué imprime?", "14",
                 "a * a multiplica posición por posición: [1 4 9], que suma 14.",
                 codigo=NP + "a = np.array([1, 2, 3])\nprint((a * a).sum())", es_salida=True),
        escribir("¿Qué imprime? (recuerda: los arrays se muestran sin comas)", "[2 4 6]",
                 "Cada número del array se multiplica por 2.",
                 codigo=NP + "a = np.array([1, 2, 3])\nprint(a * 2)", es_salida=True),
        escribir("Razona: ¿qué imprime?", "[11 22 33]",
                 "Dos arrays se suman posición por posición: 10+1, 20+2 y 30+3.",
                 codigo=NP + "a = np.array([10, 20, 30])\nb = np.array([1, 2, 3])\nprint(a + b)",
                 razon=True, es_salida=True),
        opcion("¿Qué muestran estas dos líneas?",
               ["[1, 2, 1, 2] y luego [2 4]", "[2, 4] y luego [2 4]",
                "[1, 2, 1, 2] y luego [1 2 1 2]", "Un error"], 0,
               "La lista se repite; el array multiplica cada número.",
               codigo=NP + "print([1, 2] * 2)\nprint(np.array([1, 2]) * 2)", razon=True),
        programa("Crea un array con los números 10, 20 y 30 y muestra el array con 1 sumado a "
                 "cada número.\nDebe aparecer: [11 21 31]",
                 [("", "[11 21 31]")], NP + "a = np.array([10, 20, 30])\nprint(a + 1)",
                 inicial=NP, requiere=["np.array"],
                 pista="a = np.array([10, 20, 30]) y luego print(a + 1)"),
    ]),

    leccion("e6l2", "Estadísticas en un segundo", [
        info("Resumir datos",
             ".sum() suma todo, .mean() da el promedio, .max() el mayor y .min() el menor.",
             c('''
             import numpy as np
             notas = np.array([7, 9, 6, 10, 8])
             print(notas.sum())
             print(notas.mean())
             print(notas.max())
             print(notas.min())
             ''')),
        info("Redondear",
             "Los promedios pueden tener muchos decimales. np.round(numero, 1) deja solo 1.",
             c('''
             import numpy as np
             a = np.array([7, 8, 8])
             print(a.mean())
             print(np.round(a.mean(), 1))
             ''')),
        escribir("¿Qué imprime?", "5.0",
                 "(2 + 4 + 6 + 8) / 4 = 5. El promedio siempre se muestra con decimal: 5.0",
                 codigo=NP + "print(np.array([2, 4, 6, 8]).mean())", es_salida=True),
        escribir("¿Qué imprime?", "8", "El mayor es 9 y el menor es 1: 9 - 1 = 8.",
                 codigo=NP + "a = np.array([3, 8, 1, 9])\nprint(a.max() - a.min())", es_salida=True),
        escribir("Las temperaturas de 4 días fueron 20, 22, 24 y 26 grados. Si TODAS suben 2 "
                 "grados, ¿cuál es el nuevo promedio?", ["25", "25.0"],
                 "El promedio era 23. Si todos los datos suben 2, el promedio también sube 2.",
                 razon=True),
        programa("Ya existe notas = np.array([7, 9, 6, 10, 8]).\n"
                 "Muestra en dos líneas:\n1) el promedio, tal como lo da .mean() (con decimal, como 7.5)\n"
                 "2) la nota más alta (solo el número)",
                 [("", "8.0\n10")],
                 NP + "notas = np.array([7, 9, 6, 10, 8])\nprint(notas.mean())\nprint(notas.max())",
                 inicial=NP + "notas = np.array([7, 9, 6, 10, 8])\n", requiere=["mean", "max"]),
    ], minutos=3),

    leccion("e6l3", "Filtrar con condiciones", [
        info("Preguntarle a todos a la vez",
             "a > 5 compara CADA número y da un array de True y False.",
             c('''
             import numpy as np
             a = np.array([3, 8, 1, 9, 6])
             print(a > 5)
             ''')),
        info("Quedarse con los que cumplen",
             "a[a > 5] deja solo los números que cumplen. Y como True cuenta como 1, "
             "(a > 5).sum() dice CUÁNTOS cumplen.",
             c('''
             import numpy as np
             a = np.array([3, 8, 1, 9, 6])
             print(a[a > 5])
             print((a > 5).sum())
             ''')),
        escribir("¿Qué imprime?", "[2 4 6]", "Se quedan solo los números pares.",
                 codigo=NP + "a = np.array([1, 2, 3, 4, 5, 6])\nprint(a[a % 2 == 0])", es_salida=True),
        escribir("Razona: ¿qué imprime?", "3", "Los días con más de 30 grados son 31, 35 y 33.",
                 codigo=NP + "t = np.array([28, 31, 35, 29, 33])\nprint((t > 30).sum())",
                 razon=True, es_salida=True),
        escribir("Razona: ¿qué imprime?", "20",
                 "a[a > 5] es [8 6 9], que suma 23. (a > 5).sum() cuenta cuántos cumplen: 3. 23 - 3 = 20.",
                 codigo=NP + "a = np.array([3, 8, 6, 1, 9])\nprint(a[a > 5].sum() - (a > 5).sum())",
                 razon=True, es_salida=True),
        programa("Ya existe puntos = np.array([4, 7, 9, 5, 6, 10, 3]).\n"
                 "Muestra en dos líneas:\n1) cuántos estudiantes aprobaron (puntos >= 6), solo el número\n"
                 "2) el ARRAY filtrado con los puntos de quienes aprobaron (imprime el array tal cual, "
                 "se ve sin comas, como [ 7  9])",
                 [("", "4\n[ 7  9  6 10]")],
                 NP + "puntos = np.array([4, 7, 9, 5, 6, 10, 3])\n"
                      "print((puntos >= 6).sum())\nprint(puntos[puntos >= 6])",
                 inicial=NP + "puntos = np.array([4, 7, 9, 5, 6, 10, 3])\n", requiere=[">="],
                 pista="(puntos >= 6).sum() cuenta; puntos[puntos >= 6] filtra."),
    ]),

    leccion("e6l4", "Rangos y arrays especiales", [
        info("np.arange",
             "np.arange(inicio, fin, paso) funciona como range(), pero crea un array. "
             "len() dice cuántos números tiene.",
             c('''
             import numpy as np
             a = np.arange(0, 10, 2)
             print(a)
             print(len(a))
             ''')),
        info("Arrays de ceros y unos",
             "np.zeros y np.ones crean arrays llenos de 0 o de 1. Sirven como punto de partida, "
             "por ejemplo para un marcador.",
             c('''
             import numpy as np
             print(np.zeros(5, dtype=int))
             print(np.ones(3, dtype=int) * 7)
             ''')),
        escribir("¿Qué imprime?", "[0 3 6 9]", "Empieza en 0, avanza de 3 en 3 y se detiene antes del 10.",
                 codigo=NP + "print(np.arange(0, 10, 3))", es_salida=True),
        escribir("Razona: ¿qué imprime?", "9", "Los números son 5, 10, 15, ..., 45: son 9 (el 50 no entra).",
                 codigo=NP + "print(len(np.arange(5, 50, 5)))", razon=True, es_salida=True),
        opcion("¿Qué imprime?", ["[10 20 30]", "[1 2 3 10]", "[10 20 30 40]", "[0 10 20 30]"], 0,
               "np.arange(1, 4) es [1 2 3], y por 10 da [10 20 30].",
               codigo=NP + "print(np.arange(1, 4) * 10)", es_salida=True),
        programa("Usa np.arange para mostrar los múltiplos de 10 desde 10 hasta 90.\n"
                 "Debe aparecer: [10 20 30 40 50 60 70 80 90]",
                 [("", "[10 20 30 40 50 60 70 80 90]")], NP + "print(np.arange(10, 100, 10))",
                 inicial=NP, requiere=["arange"], pista="El fin no se incluye: usa 100 como fin."),
    ], minutos=3),

    leccion("e6l5", "Tablas de números (2D)", [
        info("Arrays con filas y columnas",
             "Un array puede ser una tabla: una lista de filas. .shape dice (filas, columnas).",
             c('''
             import numpy as np
             m = np.array([[1, 2, 3],
                           [4, 5, 6]])
             print(m)
             print(m.shape)
             ''')),
        info("Buscar en la tabla",
             "m[fila, columna] da un número (¡ambos empiezan en 0!). m[0] es la primera fila "
             "y m.sum() suma toda la tabla.",
             c('''
             import numpy as np
             m = np.array([[1, 2, 3], [4, 5, 6]])
             print(m[1, 2])
             print(m[0])
             print(m.sum())
             ''')),
        escribir("¿Qué imprime?", ["(2, 3)", "(2,3)"], "2 filas y 3 columnas.",
                 codigo=NP + "m = np.array([[1, 2, 3], [4, 5, 6]])\nprint(m.shape)", es_salida=True),
        escribir("¿Qué imprime?", "4", "Fila 1 (la segunda), columna 0 (la primera).",
                 codigo=NP + "m = np.array([[1, 2, 3], [4, 5, 6]])\nprint(m[1, 0])", es_salida=True),
        escribir("Razona: ¿qué imprime?", "10", "m[0, 1] es 4 y m[1, 0] es 6: 4 + 6 = 10.",
                 codigo=NP + "m = np.array([[2, 4], [6, 8]])\nprint(m[0, 1] + m[1, 0])",
                 razon=True, es_salida=True),
        programa("Crea la tabla [[1, 2], [3, 4]] como array y muestra en dos líneas (solo los números):\n"
                 "1) la suma de todos sus números\n2) el número de la fila 1, columna 0 (se cuenta desde 0)",
                 [("", "10\n3")], NP + "m = np.array([[1, 2], [3, 4]])\nprint(m.sum())\nprint(m[1, 0])",
                 inicial=NP, requiere=["np.array"]),
    ]),
]

# ──────────────────────────────────────────────────────────────────────────
# ETAPA 7 · Pandas (necesita pandas; la app ofrece instalarla)
# ──────────────────────────────────────────────────────────────────────────
PD = "import pandas as pd\n"
GOLES = PD + 'goles = pd.Series([3, 1, 4], index=["Ana", "Leo", "Mia"])\n'
CHICOS = PD + 'df = pd.DataFrame({"nombre": ["Ana", "Leo", "Mia"], "edad": [12, 11, 13]})\n'
CSV_GOLES = c('''
import io
import pandas as pd
texto = """nombre,equipo,goles
Ana,rojo,3
Leo,azul,2
Mia,rojo,1
Teo,azul,4"""
df = pd.read_csv(io.StringIO(texto))
''') + "\n"

E7 = [
    leccion("e7l1", "Pandas y las Series", [
        info("Pandas: Excel con superpoderes",
             "Pandas es la librería más usada del mundo para analizar datos. Se importa como pd. "
             "Una Series es una columna de datos, y cada dato tiene una etiqueta.",
             GOLES + "print(goles)"),
        info("Preguntarle cosas a una Series",
             "goles[\"Leo\"] busca por etiqueta. .sum(), .mean() y .max() funcionan como en NumPy. "
             ".idxmax() dice la ETIQUETA del valor más grande.",
             GOLES + 'print(goles["Leo"])\nprint(goles.sum())\nprint(goles.idxmax())'),
        escribir("¿Qué imprime?", "7",
                 'goles["Ana"] es 3, goles["Leo"] es 1 y el máximo es 4: 3 × 1 + 4 = 7.',
                 codigo=GOLES + 'print(goles["Ana"] * goles["Leo"] + goles.max())', es_salida=True),
        escribir("¿Qué imprime?", "4", "La etiqueta \"Mia\" tiene el valor 4.",
                 codigo=GOLES + 'print(goles["Mia"])', es_salida=True),
        escribir("Razona: ¿qué imprime?", "Mia",
                 "idxmax() no da el número más grande (4), sino su ETIQUETA: Mia.",
                 codigo=GOLES + "print(goles.idxmax())", razon=True, es_salida=True),
        escribir("Razona: ¿qué imprime?", "False",
                 "El promedio es 8 / 3 = 2.66..., que no es mayor que los 3 goles de Ana.",
                 codigo=GOLES + 'print(goles.mean() > goles["Ana"])', razon=True, es_salida=True),
        programa('Ya existe ventas = pd.Series([12, 30, 25], index=["lunes", "martes", "miércoles"]).\n'
                 "Muestra en dos líneas: el NOMBRE del día con más ventas (por ejemplo lunes) y "
                 "el total vendido (solo el número).",
                 [("", "martes\n67")],
                 PD + 'ventas = pd.Series([12, 30, 25],\n'
                      '                   index=["lunes", "martes", "miércoles"])\n'
                      "print(ventas.idxmax())\nprint(ventas.sum())",
                 inicial=PD + 'ventas = pd.Series([12, 30, 25],\n'
                      '                   index=["lunes", "martes", "miércoles"])\n',
                 requiere=["idxmax", "sum"]),
    ]),

    leccion("e7l2", "DataFrames: tablas de datos", [
        info("Una tabla en Python",
             "Un DataFrame es una tabla con filas y columnas, como una hoja de cálculo. "
             "Se puede crear con un diccionario: cada clave es una columna.",
             CHICOS + "print(df)"),
        info("Explorar la tabla",
             "df.shape da (filas, columnas), len(df) el número de filas y df[\"edad\"] una "
             "columna (que es una Series).",
             CHICOS + 'print(df.shape)\nprint(len(df))\nprint(df["edad"].mean())'),
        escribir("¿Qué imprime?", "15.0",
                 "len(df) es 3 (filas) y el promedio de 12, 11 y 13 es 12.0: 3 + 12.0 = 15.0.",
                 codigo=CHICOS + 'print(len(df) + df["edad"].mean())', es_salida=True),
        escribir("Razona: ¿qué imprime?", "Mia",
                 'idxmax() da la etiqueta de la edad mayor (la fila 2), y en esa fila el nombre es Mia.',
                 codigo=CHICOS + 'print(df["nombre"][df["edad"].idxmax()])', razon=True, es_salida=True),
        opcion("La tabla df tiene las columnas nombre y edad. ¿Qué código da la edad PROMEDIO?",
               ['df["edad"].mean()', 'df.mean("edad")', 'df["mean"]["edad"]', 'mean(df["edad"])'], 0,
               'Primero eliges la columna (df["edad"], una Series) y después le pides .mean().',
               opciones_codigo=True),
        escribir("Una tabla guarda 30 estudiantes (filas) y, de cada uno: nombre, edad, curso y nota. "
                 "¿Qué mostraría df.shape?", ["(30, 4)", "(30,4)"],
                 "30 filas y 4 columnas.", razon=True),
        programa('Ya existe df = pd.DataFrame({"animal": ["perro", "gallina", "araña"], "patas": [4, 2, 8]}).\n'
                 "Muestra en dos líneas (solo los números): cuántas filas tiene la tabla y la suma de "
                 "la columna patas.",
                 [("", "3\n14")],
                 PD + 'df = pd.DataFrame({"animal": ["perro", "gallina", "araña"],\n'
                      '                   "patas": [4, 2, 8]})\n'
                      'print(len(df))\nprint(df["patas"].sum())',
                 inicial=PD + 'df = pd.DataFrame({"animal": ["perro", "gallina", "araña"],\n'
                      '                   "patas": [4, 2, 8]})\n',
                 requiere=["sum"]),
    ]),

    leccion("e7l3", "Filtrar filas", [
        info("Elegir las filas que cumplen",
             "df[df[\"edad\"] > 11] deja solo las filas donde la edad es mayor que 11.",
             CHICOS + 'print(df[df["edad"] > 11])'),
        info("Varias condiciones y listas",
             "Para unir condiciones en pandas se usa & (y) o | (o), con cada condición entre "
             "paréntesis. .tolist() convierte una columna en una lista normal.",
             CHICOS + 'mayores = df[(df["edad"] > 11) & (df["edad"] < 13)]\nprint(mayores["nombre"].tolist())'),
        escribir("¿Qué imprime?", "2", "Ana (12) y Mia (13) tienen 12 años o más.",
                 codigo=CHICOS + 'print(len(df[df["edad"] >= 12]))', es_salida=True),
        escribir("¿Qué imprime?", ["['Ana', 'Leo']", "['Ana','Leo']"], "Ana (12) y Leo (11) tienen menos de 13.",
                 codigo=CHICOS + 'print(df[df["edad"] < 13]["nombre"].tolist())', es_salida=True),
        opcion("¿Qué código da los productos que cuestan menos de 5 Y de los que queda stock?",
               ['df[(df["precio"] < 5) & (df["stock"] > 0)]',
                'df[df["precio"] < 5 and df["stock"] > 0]',
                'df[(df["precio"] < 5) | (df["stock"] > 0)]',
                'df["precio"] < 5'], 0,
               "En pandas se usa & (no and) y cada condición va entre paréntesis. | significa «o».",
               razon=True, opciones_codigo=True),
        programa('Ya existe df = pd.DataFrame({"nombre": ["Ana", "Leo", "Mia", "Teo"], "nota": [9, 5, 7, 4]}).\n'
                 "Muestra la LISTA de nombres de quienes aprobaron (nota >= 6), con .tolist().\n"
                 "Se ve así, por ejemplo: ['Leo', 'Teo']",
                 [("", "['Ana', 'Mia']")],
                 PD + 'df = pd.DataFrame({"nombre": ["Ana", "Leo", "Mia", "Teo"],\n'
                      '                   "nota": [9, 5, 7, 4]})\n'
                      'print(df[df["nota"] >= 6]["nombre"].tolist())',
                 inicial=PD + 'df = pd.DataFrame({"nombre": ["Ana", "Leo", "Mia", "Teo"],\n'
                      '                   "nota": [9, 5, 7, 4]})\n',
                 requiere=[">="], pista='df[df["nota"] >= 6]["nombre"].tolist()'),
    ]),

    leccion("e7l4", "Ordenar y crear columnas", [
        info("Ordenar la tabla",
             "sort_values(\"columna\") ordena de menor a mayor; con ascending=False, de mayor a menor. "
             ".iloc[0] da el primer elemento.",
             PD + 'df = pd.DataFrame({"nombre": ["Ana", "Leo", "Mia"], "puntos": [7, 9, 8]})\n'
                  'ranking = df.sort_values("puntos", ascending=False)\nprint(ranking)\n'
                  'print(ranking["nombre"].iloc[0])'),
        info("Columnas calculadas",
             "Puedes crear una columna nueva a partir de otras. El cálculo se hace en todas las filas a la vez.",
             PD + 'df = pd.DataFrame({"producto": ["lápiz", "cuaderno"], "precio": [2, 5], "cantidad": [10, 3]})\n'
                  'df["total"] = df["precio"] * df["cantidad"]\nprint(df)'),
        escribir("¿Qué imprime?", ["['Ana', 'Mia', 'Leo']", "['Ana','Mia','Leo']"],
                 "Ordenados de menor a mayor puntaje: Ana (7), Mia (8), Leo (9).",
                 codigo=PD + 'df = pd.DataFrame({"nombre": ["Ana", "Leo", "Mia"], "puntos": [7, 9, 8]})\n'
                             'print(df.sort_values("puntos")["nombre"].tolist())', es_salida=True),
        escribir("Razona: ¿qué imprime?", "Leo", "De mayor a menor, el primero es Leo con 9 puntos.",
                 codigo=PD + 'df = pd.DataFrame({"nombre": ["Ana", "Leo", "Mia"], "puntos": [7, 9, 8]})\n'
                             'print(df.sort_values("puntos", ascending=False)["nombre"].iloc[0])',
                 razon=True, es_salida=True),
        escribir("¿Qué imprime?", "48", "Los dobles son 14, 18 y 16, que suman 48.",
                 codigo=PD + 'df = pd.DataFrame({"puntos": [7, 9, 8]})\ndf["doble"] = df["puntos"] * 2\n'
                             'print(df["doble"].sum())', es_salida=True),
        programa("Ya existe una tabla con equipos, partidos ganados y empatados.\n"
                 "Crea la columna puntos = ganados * 3 + empatados y muestra SOLO el nombre del equipo "
                 "con más puntos (por ejemplo: Verde).",
                 [("", "Azul")],
                 PD + 'df = pd.DataFrame({"equipo": ["Rojo", "Azul", "Verde"],\n'
                      '                   "ganados": [5, 7, 4],\n'
                      '                   "empatados": [3, 1, 6]})\n'
                      'df["puntos"] = df["ganados"] * 3 + df["empatados"]\n'
                      'print(df.sort_values("puntos", ascending=False)["equipo"].iloc[0])',
                 inicial=PD + 'df = pd.DataFrame({"equipo": ["Rojo", "Azul", "Verde"],\n'
                              '                   "ganados": [5, 7, 4],\n'
                              '                   "empatados": [3, 1, 6]})\n',
                 requiere=['"puntos"|\'puntos\''],
                 pista='df["puntos"] = df["ganados"] * 3 + df["empatados"]; luego ordena y usa .iloc[0]'),
    ], minutos=5),

    leccion("e7l5", "Agrupar y leer archivos CSV", [
        info("Archivos CSV",
             "Un CSV es un archivo de texto con datos separados por comas. Pandas lo lee con "
             "pd.read_csv(\"archivo.csv\"). Aquí el CSV viene dentro de un texto (con io.StringIO) "
             "para que puedas probarlo sin archivos.",
             CSV_GOLES + "print(df)"),
        info("Agrupar datos",
             "groupby(\"equipo\") junta las filas de cada equipo para calcular algo de cada grupo. "
             "value_counts() cuenta cuántas veces aparece cada valor.",
             CSV_GOLES + 'print(df.groupby("equipo")["goles"].sum())\nprint(df["equipo"].value_counts())'),
        escribir("¿Qué imprime? (usa los datos del CSV de arriba)", "6",
                 "Leo (2) y Teo (4) son del equipo azul: 2 + 4 = 6.",
                 codigo=CSV_GOLES + 'print(df.groupby("equipo")["goles"].sum()["azul"])', es_salida=True),
        escribir("Razona: ¿qué imprime?", "2", "Ana y Mia son del equipo rojo: aparece 2 veces.",
                 codigo=CSV_GOLES + 'print(df["equipo"].value_counts()["rojo"])', razon=True, es_salida=True),
        escribir("Razona: ¿qué imprime?", "3",
                 "El máximo del equipo azul es 4 (Teo) y el mínimo de toda la columna es 1 (Mia): 4 - 1 = 3.",
                 codigo=CSV_GOLES + 'print(df.groupby("equipo")["goles"].max()["azul"] - df["goles"].min())',
                 razon=True, es_salida=True),
        programa("Ya existe una tabla de ventas leída desde un CSV.\n"
                 "Muestra cuántas unidades de pan se vendieron en total (solo el número). "
                 "Ojo: pan aparece en varias filas.",
                 [("", "8")],
                 c('''
                 import io
                 import pandas as pd
                 texto = """producto,cantidad
                 pan,3
                 leche,2
                 pan,5
                 huevos,6
                 leche,1"""
                 df = pd.read_csv(io.StringIO(texto))
                 print(df.groupby("producto")["cantidad"].sum()["pan"])
                 '''),
                 inicial=c('''
                 import io
                 import pandas as pd
                 texto = """producto,cantidad
                 pan,3
                 leche,2
                 pan,5
                 huevos,6
                 leche,1"""
                 df = pd.read_csv(io.StringIO(texto))
                 ''') + "\n",
                 requiere=["groupby|=="],
                 pista='df.groupby("producto")["cantidad"].sum()["pan"]'),
    ]),
]

MASCOTAS = PD + ('df = pd.DataFrame({"nombre": ["Toby", "Misu", "Rex", "Luna", "Coco"],\n'
                 '                   "tipo": ["perro", "gato", "perro", "gato", "loro"],\n'
                 '                   "edad": [3, 5, 8, 2, 4]})\n')

# ──────────────────────────────────────────────────────────────────────────
# EXÁMENES DE SALTO
# Banco de preguntas para «saltar etapas»: quien ya sabe puede hacer el examen
# directamente y, si lo aprueba, pasar a la etapa siguiente.
# ──────────────────────────────────────────────────────────────────────────
EXAMEN_E1 = [
    opcion("¿Qué imprime?", ["4", "3", "7", "3.33"], 0,
           "10 // 3 = 3 y 10 % 3 = 1. Entonces 3 + 1 = 4.",
           codigo="print(10 // 3 + 10 % 3)", razon=True, es_salida=True),
    escribir("¿Qué imprime?", "3",
             "a pasa a valer 3 + 4 = 7. Luego b = 7 - 4 = 3.",
             codigo=c('''
             a = 3
             b = 4
             a = a + b
             b = a - b
             print(b)
             '''), razon=True, es_salida=True),
    opcion("¿Qué imprime?", ["6", "222", "2 2 2", "Error"], 1,
           "\"2\" es texto: repetirlo 3 veces da \"222\".",
           codigo='print("2" * 3)', es_salida=True),
    escribir("Un videojuego guarda el tiempo en segundos: t = 200. Escribe la expresión que da los "
             "MINUTOS completos.", ["t // 60", "t//60"],
             "// da la parte entera de la división: 200 // 60 = 3 (y sobran 20 segundos).",
             razon=True, contexto="t = 200"),
    escribir("Razona: ¿qué imprime?", "91",
             "int(a) * b = 7 × 3 = 21. a + \"0\" pega textos: \"70\", que convertido es 70. 21 + 70 = 91.",
             codigo='a = "7"\nb = 3\nprint(int(a) * b + int(a + "0"))', razon=True, es_salida=True),
    programa("Un bus sale a una hora en punto (de 0 a 23) y el viaje dura cierta cantidad de minutos. "
             "Pide la hora de salida y la duración (en ese orden) y muestra la hora de llegada:\n\n"
             "Llegada: 15 h 5 min\n\n(salida 13, duración 125). Si pasa de la medianoche, la hora vuelve "
             "a empezar desde 0: salida 22 y 150 minutos → Llegada: 0 h 30 min",
             [("13\n125", "Llegada: 15 h 5 min"), ("22\n150", "Llegada: 0 h 30 min"),
              ("8\n45", "Llegada: 8 h 45 min"), ("23\n1500", "Llegada: 0 h 0 min")],
             'h = int(input())\nm = int(input())\nprint(f"Llegada: {(h + m // 60) % 24} h {m % 60} min")',
             requiere=["input"],
             pista="m // 60 son las horas completas del viaje y m % 60 los minutos sueltos. "
                   "% 24 hace que la hora dé la vuelta después de las 23."),
    programa("Pide una cantidad de segundos y muéstrala en minutos y segundos así:\n\n"
             "2 min 10 s\n\n(para 130 segundos)",
             [("130", "2 min 10 s"), ("59", "0 min 59 s"), ("600", "10 min 0 s")],
             't = int(input())\nprint(f"{t // 60} min {t % 60} s")',
             requiere=["input"], pista="Minutos: t // 60. Segundos que sobran: t % 60."),
]

EXAMEN_E2 = [
    escribir("¿Qué imprime?", "FizzBuzz", "15 es divisible entre 3 y entre 5: se cumple la primera condición.",
             codigo=c('''
             x = 15
             if x % 3 == 0 and x % 5 == 0:
                 print("FizzBuzz")
             elif x % 3 == 0:
                 print("Fizz")
             else:
                 print(x)
             '''), razon=True, es_salida=True),
    opcion("¿Qué imprime?", ["True", "False", "Error", "None"], 1,
           "not True es False; False or False es False.",
           codigo="print(not True or False)", es_salida=True),
    opcion("Si a = 5, b = 8 y c = 5, ¿cuál de estas es True?",
           ["a > b", "a == c and b < c", "a == c or b < c", "not (a <= c)"], 2,
           "a == c es True, y con or basta con una verdadera.",
           razon=True, opciones_codigo=True),
    escribir("¿Qué imprime?", "joven", "14 no es < 12, pero sí es < 18.",
             codigo=c('''
             edad = 14
             if edad < 12:
                 print("niño")
             elif edad < 18:
                 print("joven")
             else:
                 print("adulto")
             '''), es_salida=True),
    programa("Pide tres números (un input por número) y muestra el MAYOR (solo el número).\n"
             "Usa if (sin usar max).\n\nEjemplo: si escriben 3, 9 y 4, debe aparecer: 9",
             [("3\n9\n4", "9"), ("7\n2\n7", "7"), ("-1\n-5\n-3", "-1"), ("1\n2\n8", "8")],
             c('''
             a = int(input())
             b = int(input())
             c = int(input())
             mayor = a
             if b > mayor:
                 mayor = b
             if c > mayor:
                 mayor = c
             print(mayor)
             '''), requiere=["if"],
             pista="Guarda el primero como «mayor» y compáralo con los otros dos."),
    programa("Año bisiesto. Un año es bisiesto si es divisible entre 4, EXCEPTO los que son "
             "divisibles entre 100, a menos que también lo sean entre 400.\n"
             "Pide un año y muestra Bisiesto o No bisiesto.",
             [("2024", "Bisiesto"), ("1900", "No bisiesto"), ("2000", "Bisiesto"),
              ("2023", "No bisiesto")],
             c('''
             a = int(input())
             if (a % 4 == 0 and a % 100 != 0) or a % 400 == 0:
                 print("Bisiesto")
             else:
                 print("No bisiesto")
             '''), requiere=["if"],
             pista="(a % 4 == 0 and a % 100 != 0) or a % 400 == 0"),
]

EXAMEN_E3 = [
    escribir("¿Qué imprime?", "25", "Suma los impares 1 + 3 + 5 + 7 + 9 = 25.",
             codigo=c('''
             s = 0
             for i in range(1, 11, 2):
                 s += i
             print(s)
             '''), es_salida=True),
    escribir("Razona: ¿qué imprime?", "6",
             "x: 100 → 50 → 25 → 12 → 6 → 3 → 1. Son 6 divisiones.",
             codigo=c('''
             x = 100
             c = 0
             while x > 1:
                 x = x // 2
                 c += 1
             print(c)
             '''), razon=True, es_salida=True),
    opcion("¿Cuántas veces se ejecuta print?", ["6", "16", "10", "4"], 0,
           "Cuando i vale 0, 1, 2, 3 el bucle de adentro da 0, 1, 2 y 3 vueltas: 0+1+2+3 = 6.",
           codigo="for i in range(4):\n    for j in range(i):\n        print(j)", razon=True),
    opcion("¿Cuál imprime 5, 4, 3, 2, 1 (uno por línea)?",
           ["for i in range(5, 0, -1):\n    print(i)", "for i in range(5):\n    print(i)",
            "for i in range(1, 6):\n    print(i)", "for i in range(5, 1, -1):\n    print(i)"], 0,
           "Con paso -1 cuenta hacia atrás y se detiene ANTES del 0.", opciones_codigo=True),
    programa("Factorial: pide un número n y muestra n! = 1 × 2 × ... × n.\n"
             "Por ejemplo, para 5 muestra 120.",
             [("5", "120"), ("1", "1"), ("3", "6"), ("6", "720")],
             "n = int(input())\nf = 1\nfor i in range(1, n + 1):\n    f *= i\nprint(f)",
             requiere=["for|while"], pista="Empieza con f = 1 y multiplícalo en cada vuelta."),
    programa("Pide un número n y dibuja un triángulo de asteriscos. Para 3:\n\n*\n**\n***",
             [("3", "*\n**\n***"), ("1", "*"), ("5", "*\n**\n***\n****\n*****")],
             'n = int(input())\nfor i in range(1, n + 1):\n    print("*" * i)',
             requiere=["for|while"]),
]

EXAMEN_E4 = [
    escribir("¿Qué imprime?", "4", "l[0] + l[1] = 3 + 1 = 4, se agrega al final y l[-1] es ese 4.",
             codigo="l = [3, 1, 2]\nl.append(l[0] + l[1])\nprint(l[-1])", razon=True, es_salida=True),
    escribir("¿Qué imprime?", "yth", "Índices 1, 2 y 3 de \"Python\": y, t, h.",
             codigo='print("Python"[1:4])', es_salida=True),
    opcion("Razona: ¿qué imprime?", ["True", "False", "radar", "Da un error"], 1,
           "«radar» sí es palíndromo, pero «Radar» al revés es «radaR»: la mayúscula queda al final. "
           "Con and basta una falsa: False.",
           codigo='print("radar"[::-1] == "radar" and "Radar"[::-1] == "Radar")', razon=True, es_salida=True),
    escribir("Razona: ¿qué imprime?", "8",
             "palabras[1] es \"gato\" (4 letras) y hay 4 palabras: 4 + 4 = 8.",
             codigo='palabras = "el gato come pescado".split()\nprint(len(palabras[1]) + len(palabras))',
             razon=True, es_salida=True),
    programa("Un palíndromo se lee igual al revés. Pide una palabra y muestra Sí si es palíndromo "
             "o No si no lo es.\n\nEjemplo: oso → Sí · casa → No",
             [("oso", "Sí"), ("casa", "No"), ("reconocer", "Sí")],
             'p = input()\nif p == p[::-1]:\n    print("Sí")\nelse:\n    print("No")',
             requiere=["if"]),
    programa("Pide una frase y muestra su palabra más larga (solo esa palabra).\n\n"
             "Ejemplo: si escriben «el elefante come», debe aparecer: elefante",
             [("el elefante come", "elefante"), ("me gusta programar", "programar"),
              ("python", "python")],
             c('''
             larga = ""
             for p in input().split():
                 if len(p) > len(larga):
                     larga = p
             print(larga)
             '''), requiere=["split"],
             pista="Recorre las palabras y guarda la que tenga más letras."),
]

EXAMEN_E5 = [
    escribir("¿Qué imprime?", "9", "mayor(3, 9) = 9; mayor(9, 5) = 9.",
             codigo=c('''
             def mayor(a, b):
                 if a > b:
                     return a
                 return b

             print(mayor(mayor(3, 9), 5))
             '''), razon=True, es_salida=True),
    escribir("¿Qué imprime?", "1", "Leo pasa a 9; 9 - 8 = 1.",
             codigo='notas = {"Ana": 8, "Leo": 6}\nnotas["Leo"] += 3\nprint(notas["Leo"] - notas["Ana"])',
             es_salida=True),
    opcion("¿Qué imprime?", ["ok", "ups", "3", "3.5"], 1,
           "\"3.5\" tiene punto decimal: int() no puede convertirlo y salta al except.",
           codigo='try:\n    n = int("3.5")\n    print("ok")\nexcept ValueError:\n    print("ups")',
           es_salida=True),
    opcion("¿Qué devuelve misterio([4, 7, 2])?", ["2", "4", "7", "13"], 0,
           "La función se queda con el número más pequeño de la lista.",
           codigo=c('''
           def misterio(l):
               r = l[0]
               for x in l:
                   if x < r:
                       r = x
               return r
           '''), razon=True),
    programa("Crea una función es_par(n) que DEVUELVA True si n es par y False si no.\n"
             "Pide un número y muestra lo que devuelve es_par.\n\nEjemplo: si escriben 4, debe aparecer: True",
             [("4", "True"), ("7", "False"), ("0", "True")],
             "def es_par(n):\n    return n % 2 == 0\n\nprint(es_par(int(input())))",
             requiere=["def es_par", "return"]),
    programa("Votación: pide 5 votos (un input por voto, cada uno es un nombre) y muestra el nombre "
             "de quien ganó (el que tenga más votos; no habrá empates).\n\n"
             "Ejemplo: ana, leo, ana, mia, ana → debe aparecer: ana",
             [("ana\nleo\nana\nmia\nana", "ana"), ("leo\nleo\nmia\nmia\nleo", "leo"),
              ("sol\nmar\nmar\nmar\nsol", "mar")],
             c('''
             votos = {}
             for i in range(5):
                 n = input()
                 votos[n] = votos.get(n, 0) + 1
             ganador = ""
             for n, v in votos.items():
                 if ganador == "" or v > votos[ganador]:
                     ganador = n
             print(ganador)
             '''), pista="Cuenta con un diccionario: votos[n] = votos.get(n, 0) + 1"),
]

EXAMEN_E6 = [
    escribir("¿Qué imprime?", "[1 2 3]", "Cada número se divide (división entera) entre 5.",
             codigo=NP + "a = np.array([5, 10, 15])\nprint(a // 5)", es_salida=True),
    escribir("Razona: ¿qué imprime?", "2", "Los impares del array son 15 y 23.",
             codigo=NP + "a = np.array([4, 8, 15, 16, 23, 42])\nprint((a % 2 == 1).sum())",
             razon=True, es_salida=True),
    opcion("¿Qué imprime?", ["2", "2.0", "6", "[1 2 3]"], 1,
           "El promedio de 1, 2 y 3 es 2, y mean() lo muestra con decimal.",
           codigo=NP + "print(np.array([1, 2, 3]).mean())", es_salida=True),
    escribir("¿Qué imprime?", ["(3, 2)", "(3,2)"], "3 filas de 2 números cada una.",
             codigo=NP + "m = np.array([[1, 2], [3, 4], [5, 6]])\nprint(m.shape)", es_salida=True),
    programa("Ya existe temps = np.array([18, 25, 31, 22, 35, 28, 30]) (temperaturas de una semana).\n"
             "Muestra en tres líneas (solo los números):\n1) la temperatura máxima\n"
             "2) cuántos días pasaron de 27 grados (más de 27)\n"
             "3) el promedio redondeado a 1 decimal con np.round (se ve como 26.4)",
             [("", "35\n4\n27.0")],
             NP + "temps = np.array([18, 25, 31, 22, 35, 28, 30])\nprint(temps.max())\n"
                  "print((temps > 27).sum())\nprint(np.round(temps.mean(), 1))",
             inicial=NP + "temps = np.array([18, 25, 31, 22, 35, 28, 30])\n", requiere=["max", ">"]),
    programa("Pide un número n y muestra un array con los cuadrados del 1 al n.\n"
             "Para 3 debe aparecer: [1 4 9]",
             [("3", "[1 4 9]"), ("5", "[ 1  4  9 16 25]")],
             NP + "n = int(input())\na = np.arange(1, n + 1)\nprint(a ** 2)",
             inicial=NP, requiere=["arange|array"], pista="np.arange(1, n + 1) ** 2"),
]

EXAMEN_E7 = [
    escribir("¿Qué imprime?", "b", "idxmin() da la etiqueta del valor más pequeño (3).",
             codigo=PD + 's = pd.Series([5, 3, 8], index=["a", "b", "c"])\nprint(s.idxmin())', es_salida=True),
    escribir("¿Qué imprime?", "7", "Se quedan las filas 3 y 4, que suman 7.",
             codigo=PD + 'df = pd.DataFrame({"x": [1, 2, 3, 4]})\nprint(df[df["x"] > 2]["x"].sum())',
             es_salida=True),
    opcion('Una tabla tiene 5 filas y 3 columnas (a, b y c). ¿Qué muestra df.shape después de '
           'hacer df["total"] = df["a"] + df["b"]?', ["(5, 4)", "(6, 3)", "(5, 3)", "(6, 4)"], 0,
           "Se agrega una COLUMNA nueva (total); las filas siguen siendo 5.", razon=True),
    escribir("Razona: ¿qué imprime?", "9.0", "En el curso A están Ana (8) y Mia (10): su promedio es 9.0.",
             codigo=PD + 'df = pd.DataFrame({"nombre": ["Ana", "Leo", "Mia", "Teo"],\n'
                         '                   "curso": ["A", "B", "A", "B"], "nota": [8, 6, 10, 7]})\n'
                         'print(df.groupby("curso")["nota"].mean()["A"])', razon=True, es_salida=True),
    programa("Ya existe una tabla de mascotas (nombre, tipo, edad).\n"
             "Muestra en dos líneas: cuántos perros hay (solo el número) y el nombre de la mascota "
             "más vieja (solo el nombre).",
             [("", "2\nRex")],
             MASCOTAS + 'print(len(df[df["tipo"] == "perro"]))\n'
                        'print(df.sort_values("edad", ascending=False)["nombre"].iloc[0])',
             inicial=MASCOTAS, requiere=["=="]),
    programa("Ya existe la tabla de goles leída del CSV (nombre, equipo, goles).\n"
             "Pide el nombre de un equipo con input() (rojo o azul) y muestra el total de goles de ese "
             "equipo (solo el número).",
             [("rojo", "4"), ("azul", "6")],
             CSV_GOLES + 'equipo = input()\nprint(df[df["equipo"] == equipo]["goles"].sum())',
             inicial=CSV_GOLES, requiere=["input"]),
]


# ──────────────────────────────────────────────────────────────────────────
# PROYECTOS FINALES DE ETAPA
# Cada etapa termina con un proyecto práctico de razonamiento: una historia y
# 3 partes que se construyen una sobre otra (el código de una parte pasa a la
# siguiente). Solo usan lo aprendido hasta esa etapa.
# ──────────────────────────────────────────────────────────────────────────
PROYECTO_E1 = proyecto(
    "El kiosko de la escuela",
    "¡Tu curso abrió un kiosko para juntar dinero para el paseo de fin de año! Vas a "
    "programar la caja registradora paso a paso. Primero calculará cuánto se vendió, después "
    "cuánto falta para la meta y al final te ayudará con el inventario de sándwiches.",
    [
        hito("Calcular la venta",
             "Pide el PRECIO de un sándwich y la CANTIDAD vendida (en ese orden) y muestra:\n\n"
             "Total: 30\n\n(para precio 3 y cantidad 10)",
             [("3\n10", "Total: 30"), ("5\n7", "Total: 35")],
             c('''
             precio = int(input())
             cantidad = int(input())
             total = precio * cantidad
             print(f"Total: {total}")
             '''), pista="Guarda el total en una variable: lo vas a necesitar en la siguiente parte."),
        hito("¿Cuánto falta para la meta?",
             "Ahora pide un tercer dato: la META de dinero del curso. Debajo del total, muestra "
             "cuánto falta para alcanzarla:\n\nTotal: 30\nFalta: 20\n\n(precio 3, cantidad 10, meta 50)",
             [("3\n10\n50", "Total: 30\nFalta: 20"), ("5\n7\n100", "Total: 35\nFalta: 65")],
             c('''
             precio = int(input())
             cantidad = int(input())
             total = precio * cantidad
             print(f"Total: {total}")
             meta = int(input())
             print(f"Falta: {meta - total}")
             '''), pista="Lo que falta es la meta menos lo que ya se juntó."),
        hito("El inventario de sándwiches",
             "Los sándwiches llegan en CAJAS DE 6. Con la cantidad vendida, muestra también cuántas "
             "cajas completas se usaron y cuántos sándwiches se vendieron de la última caja abierta "
             "(los sueltos):\n\nTotal: 30\nFalta: 20\nCajas completas: 1\nSueltos: 4\n\n"
             "Piensa: ¿qué operaciones de Python sirven para repartir en grupos iguales?",
             [("3\n10\n50", "Total: 30\nFalta: 20\nCajas completas: 1\nSueltos: 4"),
              ("5\n7\n100", "Total: 35\nFalta: 65\nCajas completas: 1\nSueltos: 1"),
              ("2\n18\n40", "Total: 36\nFalta: 4\nCajas completas: 3\nSueltos: 0")],
             c('''
             precio = int(input())
             cantidad = int(input())
             total = precio * cantidad
             print(f"Total: {total}")
             meta = int(input())
             print(f"Falta: {meta - total}")
             print(f"Cajas completas: {cantidad // 6}")
             print(f"Sueltos: {cantidad % 6}")
             '''), requiere=["//", "%"],
             pista="// dice cuántos grupos completos de 6 caben, y % lo que sobra."),
    ])

PROYECTO_E2 = proyecto(
    "El robot taquillero del cine",
    "El cine de tu barrio quiere un robot que atienda la taquilla. Debe recomendar una película "
    "según la edad y calcular el precio de la entrada aplicando las promociones. ¡Cuidado con "
    "los casos límite: una edad justo en el borde puede cambiarlo todo!",
    [
        hito("Recomendar la película",
             "Pide la EDAD y recomienda:\n"
             "• menos de 13 años → Película: Animada\n"
             "• de 13 a 17 años → Película: Aventura\n"
             "• 18 o más → Película: Cualquiera",
             [("10", "Película: Animada"), ("13", "Película: Aventura"), ("17", "Película: Aventura"),
              ("18", "Película: Cualquiera")],
             c('''
             edad = int(input())
             if edad < 13:
                 print("Película: Animada")
             elif edad < 18:
                 print("Película: Aventura")
             else:
                 print("Película: Cualquiera")
             '''), requiere=["elif"],
             pista="Revisa los bordes: con 13 años ya NO es Animada, y con 18 ya es Cualquiera."),
        hito("El precio según el día",
             "Ahora pide también el DÍA de la semana (en minúsculas, después de la edad). "
             "La entrada cuesta 6, pero los martes es día del espectador y cuesta 4. "
             "Muestra debajo:\n\nPrecio: 6",
             [("10\nlunes", "Película: Animada\nPrecio: 6"),
              ("30\nmartes", "Película: Cualquiera\nPrecio: 4")],
             c('''
             edad = int(input())
             if edad < 13:
                 print("Película: Animada")
             elif edad < 18:
                 print("Película: Aventura")
             else:
                 print("Película: Cualquiera")
             dia = input()
             precio = 6
             if dia == "martes":
                 precio = 4
             print(f"Precio: {precio}")
             '''), pista="Usa una variable precio = 6 y cámbiala si el día es martes."),
        hito("Descuento especial",
             "Los MENORES DE 12 y los MAYORES DE 65 pagan la mitad (usa división entera //). "
             "¡El descuento también se aplica los martes! Ojo: con exactamente 12 o 65 años "
             "NO hay descuento.\n\nEjemplo: edad 70, martes →\nPelícula: Cualquiera\nPrecio: 2",
             [("70\nmartes", "Película: Cualquiera\nPrecio: 2"),
              ("10\nlunes", "Película: Animada\nPrecio: 3"),
              ("12\nmartes", "Película: Animada\nPrecio: 4"),
              ("65\nlunes", "Película: Cualquiera\nPrecio: 6"),
              ("30\nsábado", "Película: Cualquiera\nPrecio: 6")],
             c('''
             edad = int(input())
             if edad < 13:
                 print("Película: Animada")
             elif edad < 18:
                 print("Película: Aventura")
             else:
                 print("Película: Cualquiera")
             dia = input()
             precio = 6
             if dia == "martes":
                 precio = 4
             if edad < 12 or edad > 65:
                 precio = precio // 2
             print(f"Precio: {precio}")
             '''), requiere=["or"],
             pista="Primero decide el precio por el día y DESPUÉS aplica el descuento: "
                   "if edad < 12 or edad > 65: precio = precio // 2"),
    ])

PROYECTO_E3 = proyecto(
    "El cronómetro del entrenador",
    "El profe de educación física necesita analizar las vueltas de los atletas en la pista. "
    "Tu programa recibirá cuántas vueltas dio un atleta y el tiempo de cada una (en segundos). "
    "¡Solo puedes usar bucles y variables: todavía no conoces las listas!",
    [
        hito("Tiempo total",
             "Pide cuántas VUELTAS dio el atleta (n) y después el tiempo de cada vuelta, uno por "
             "línea. Muestra:\n\nTotal: 234 segundos",
             [("4\n60\n58\n61\n55", "Total: 234 segundos"), ("1\n70", "Total: 70 segundos")],
             c('''
             n = int(input())
             total = 0
             for i in range(n):
                 t = int(input())
                 total += t
             print(f"Total: {total} segundos")
             '''), requiere=["for|while"],
             pista="Un acumulador: total = 0 antes del bucle y total += t dentro."),
        hito("La mejor vuelta",
             "Muestra también cuál fue la vuelta más rápida (la primera si hay empate), con su "
             "número y su tiempo:\n\nTotal: 234 segundos\nMejor vuelta: 4 (55 s)\n\n"
             "Razona: necesitas recordar el mejor tiempo visto HASTA AHORA mientras recorres las vueltas.",
             [("4\n60\n58\n61\n55", "Total: 234 segundos\nMejor vuelta: 4 (55 s)"),
              ("3\n50\n50\n49", "Total: 149 segundos\nMejor vuelta: 3 (49 s)"),
              ("2\n40\n40", "Total: 80 segundos\nMejor vuelta: 1 (40 s)")],
             c('''
             n = int(input())
             total = 0
             mejor = 0
             mejor_vuelta = 0
             for i in range(n):
                 t = int(input())
                 total += t
                 if i == 0 or t < mejor:
                     mejor = t
                     mejor_vuelta = i + 1
             print(f"Total: {total} segundos")
             print(f"Mejor vuelta: {mejor_vuelta} ({mejor} s)")
             '''),
             pista="En la primera vuelta (i == 0) esa es la mejor. Después, si t < mejor, "
                   "actualiza mejor y mejor_vuelta = i + 1. Usa < (no <=) para quedarte con la primera."),
        hito("¿Cuántas veces mejoró?",
             "El profe quiere saber cuántas veces el atleta fue MÁS RÁPIDO que en la vuelta "
             "anterior:\n\nTotal: 234 segundos\nMejor vuelta: 4 (55 s)\nMejoras: 2\n\n"
             "(60 → 58 mejoró, 58 → 61 no, 61 → 55 mejoró)",
             [("4\n60\n58\n61\n55", "Total: 234 segundos\nMejor vuelta: 4 (55 s)\nMejoras: 2"),
              ("3\n50\n50\n49", "Total: 149 segundos\nMejor vuelta: 3 (49 s)\nMejoras: 1"),
              ("2\n40\n40", "Total: 80 segundos\nMejor vuelta: 1 (40 s)\nMejoras: 0"),
              ("1\n70", "Total: 70 segundos\nMejor vuelta: 1 (70 s)\nMejoras: 0")],
             c('''
             n = int(input())
             total = 0
             mejor = 0
             mejor_vuelta = 0
             mejoras = 0
             anterior = 0
             for i in range(n):
                 t = int(input())
                 total += t
                 if i == 0 or t < mejor:
                     mejor = t
                     mejor_vuelta = i + 1
                 if i > 0 and t < anterior:
                     mejoras += 1
                 anterior = t
             print(f"Total: {total} segundos")
             print(f"Mejor vuelta: {mejor_vuelta} ({mejor} s)")
             print(f"Mejoras: {mejoras}")
             '''),
             pista="Guarda el tiempo de la vuelta en una variable «anterior» al FINAL de cada vuelta. "
                   "Así, en la siguiente vuelta puedes comparar t < anterior."),
    ])

PROYECTO_E4 = proyecto(
    "Detectives de mensajes secretos",
    "El club de detectives de la escuela se envía mensajes en clave. Vas a crear la máquina "
    "que los transforma y analiza: primero los da vuelta, después los cifra y al final busca "
    "una palabra sospechosa.",
    [
        hito("El espejo",
             "Pide un mensaje y muéstralo AL REVÉS y en MAYÚSCULAS:\n\nAl revés: ALOH OGIMA ALOH\n\n"
             "(para el mensaje: Hola Amigo hola)",
             [("Hola Amigo hola", "Al revés: ALOH OGIMA ALOH"), ("el sol sale", "Al revés: ELAS LOS LE")],
             'm = input()\nprint(f"Al revés: {m[::-1].upper()}")',
             pista="[::-1] invierte y .upper() pasa a mayúsculas."),
        hito("El cifrado de vocales",
             "Agrega el mensaje cifrado: todo en minúsculas y cambiando a→4, e→3, i→1, o→0 "
             "(la u queda igual):\n\nAl revés: ALOH OGIMA ALOH\nSecreto: h0l4 4m1g0 h0l4",
             [("Hola Amigo hola", "Al revés: ALOH OGIMA ALOH\nSecreto: h0l4 4m1g0 h0l4"),
              ("el sol sale", "Al revés: ELAS LOS LE\nSecreto: 3l s0l s4l3")],
             c('''
             m = input()
             print(f"Al revés: {m[::-1].upper()}")
             secreto = m.lower()
             secreto = secreto.replace("a", "4").replace("e", "3")
             secreto = secreto.replace("i", "1").replace("o", "0")
             print(f"Secreto: {secreto}")
             '''), requiere=["replace"],
             pista="Primero .lower() (si no, la «A» mayúscula no se cambiaría) y después varios .replace()."),
        hito("La palabra sospechosa",
             "Pide una segunda línea: una PALABRA. Muestra cuántas veces aparece en el mensaje como "
             "palabra completa, sin importar mayúsculas:\n\n...\nApariciones: 2\n\n"
             "(mensaje «Hola Amigo hola», palabra «hola»)",
             [("Hola Amigo hola\nhola", "Al revés: ALOH OGIMA ALOH\nSecreto: h0l4 4m1g0 h0l4\nApariciones: 2"),
              ("el sol sale\nluna", "Al revés: ELAS LOS LE\nSecreto: 3l s0l s4l3\nApariciones: 0"),
              ("Sol y SOL\nsol", "Al revés: LOS Y LOS\nSecreto: s0l y s0l\nApariciones: 2")],
             c('''
             m = input()
             print(f"Al revés: {m[::-1].upper()}")
             secreto = m.lower()
             secreto = secreto.replace("a", "4").replace("e", "3")
             secreto = secreto.replace("i", "1").replace("o", "0")
             print(f"Secreto: {secreto}")
             palabra = input().lower()
             apariciones = 0
             for p in m.lower().split():
                 if p == palabra:
                     apariciones += 1
             print(f"Apariciones: {apariciones}")
             '''), requiere=["split"],
             pista="Pasa todo a minúsculas, separa el mensaje con split() y cuenta con un bucle. "
                   "Ojo: «sale» contiene «sal», pero no es la misma palabra."),
    ])

PROYECTO_E5 = proyecto(
    "El banco de la clase",
    "En tu clase usan «puntos-moneda» que se ganan con buenas tareas. Vas a programar el banco "
    "que lleva el saldo de cada estudiante. Primero registra depósitos, después controla los "
    "retiros y al final se vuelve a prueba de errores.",
    [
        hito("Registrar depósitos",
             "Pide un número n y luego n líneas con el formato «nombre cantidad» (por ejemplo: Ana 50). "
             "Al final muestra cada persona con su saldo, en el orden en que apareció:\n\n"
             "Ana: 60\nLeo: 20\n\n(para: 3 / Ana 50 / Leo 20 / Ana 10)",
             [("3\nAna 50\nLeo 20\nAna 10", "Ana: 60\nLeo: 20"), ("1\nMia 5", "Mia: 5")],
             c('''
             n = int(input())
             saldos = {}
             for i in range(n):
                 nombre, cantidad = input().split()
                 saldos[nombre] = saldos.get(nombre, 0) + int(cantidad)
             for nombre, saldo in saldos.items():
                 print(f"{nombre}: {saldo}")
             '''), requiere=["{}|dict(", ".items()"],
             pista="Un diccionario nombre → saldo. nombre, cantidad = input().split() separa la línea."),
        hito("Controlar los retiros",
             "Una cantidad NEGATIVA es un retiro. Si un retiro dejaría el saldo por debajo de 0, "
             "NO se hace y se muestra en ese momento:\n\nAna: fondos insuficientes\n\n"
             "Ejemplo (3 / Ana 50 / Ana -20 / Ana -40):\nAna: fondos insuficientes\nAna: 30",
             [("3\nAna 50\nAna -20\nAna -40", "Ana: fondos insuficientes\nAna: 30"),
              ("3\nLeo 10\nMia 5\nLeo -10", "Leo: 0\nMia: 5")],
             c('''
             n = int(input())
             saldos = {}
             for i in range(n):
                 nombre, cantidad = input().split()
                 cantidad = int(cantidad)
                 actual = saldos.get(nombre, 0)
                 if actual + cantidad < 0:
                     print(f"{nombre}: fondos insuficientes")
                 else:
                     saldos[nombre] = actual + cantidad
             for nombre, saldo in saldos.items():
                 print(f"{nombre}: {saldo}")
             '''),
             pista="Calcula cómo quedaría el saldo ANTES de guardarlo: si es menor que 0, avisa y no lo guardes."),
        hito("A prueba de errores",
             "A veces escriben mal una línea (por ejemplo «Leo diez» o solo «Mia»). En ese caso muestra "
             "«Línea inválida: » seguido de la línea, y continúa con las demás. Además, mueve la lógica "
             "del depósito/retiro a una función aplicar(saldos, nombre, cantidad).\n\n"
             "Ejemplo (4 / Ana 50 / Leo 20 / Ana -70 / Leo diez):\n"
             "Ana: fondos insuficientes\nLínea inválida: Leo diez\nAna: 50\nLeo: 20",
             [("4\nAna 50\nLeo 20\nAna -70\nLeo diez",
               "Ana: fondos insuficientes\nLínea inválida: Leo diez\nAna: 50\nLeo: 20"),
              ("2\nMia\nMia 8", "Línea inválida: Mia\nMia: 8")],
             c('''
             def aplicar(saldos, nombre, cantidad):
                 actual = saldos.get(nombre, 0)
                 if actual + cantidad < 0:
                     print(f"{nombre}: fondos insuficientes")
                 else:
                     saldos[nombre] = actual + cantidad

             n = int(input())
             saldos = {}
             for i in range(n):
                 linea = input()
                 try:
                     nombre, cantidad = linea.split()
                     cantidad = int(cantidad)
                 except ValueError:
                     print(f"Línea inválida: {linea}")
                     continue
                 aplicar(saldos, nombre, cantidad)
             for nombre, saldo in saldos.items():
                 print(f"{nombre}: {saldo}")
             '''), requiere=["def aplicar", "try", "except"],
             pista="Tanto int(\"diez\") como separar «Mia» en dos partes lanzan ValueError: "
                   "atrápalos con try/except y usa continue para seguir con la siguiente línea."),
    ])

PROYECTO_E6 = proyecto(
    "La estación meteorológica",
    "La escuela instaló un termómetro en el patio y registró la temperatura de 14 días seguidos "
    "(dos semanas). Tu programa recibirá las 14 temperaturas en UNA línea, separadas por espacios, "
    "y debe sacar conclusiones con NumPy.\n\nLa primera línea del código ya las convierte en un array:\n"
    "temps = np.array(input().split(), dtype=int)",
    [
        hito("Resumen de las dos semanas",
             "Muestra la temperatura máxima, la mínima y el promedio redondeado a 1 decimal:\n\n"
             "Máxima: 31\nMínima: 21\nPromedio: 25.7",
             [("22 25 27 24 21 26 28 30 29 23 22 25 31 27", "Máxima: 31\nMínima: 21\nPromedio: 25.7"),
              ("18 19 20 21 22 23 24 30 30 30 30 30 30 30", "Máxima: 30\nMínima: 18\nPromedio: 25.5")],
             NP + "temps = np.array(input().split(), dtype=int)\n" + c('''
             print(f"Máxima: {temps.max()}")
             print(f"Mínima: {temps.min()}")
             print(f"Promedio: {np.round(temps.mean(), 1)}")
             '''),
             inicial=NP + "temps = np.array(input().split(), dtype=int)\n", requiere=["max", "min", "mean"],
             pista="temps.max(), temps.min() y np.round(temps.mean(), 1)."),
        hito("Días de calor",
             "Agrega cuántos días hizo calor (25 grados o más) y QUÉ DÍA fue el más caluroso "
             "(el primero si hay empate). Los días se numeran desde 1.\n"
             "Nuevo: np.argmax(a) da la POSICIÓN del valor más grande (empezando en 0).\n\n"
             "...\nDías de calor: 9\nDía más caluroso: 13",
             [("22 25 27 24 21 26 28 30 29 23 22 25 31 27",
               "Máxima: 31\nMínima: 21\nPromedio: 25.7\nDías de calor: 9\nDía más caluroso: 13"),
              ("18 19 20 21 22 23 24 30 30 30 30 30 30 30",
               "Máxima: 30\nMínima: 18\nPromedio: 25.5\nDías de calor: 7\nDía más caluroso: 8")],
             NP + "temps = np.array(input().split(), dtype=int)\n" + c('''
             print(f"Máxima: {temps.max()}")
             print(f"Mínima: {temps.min()}")
             print(f"Promedio: {np.round(temps.mean(), 1)}")
             print(f"Días de calor: {(temps >= 25).sum()}")
             print(f"Día más caluroso: {np.argmax(temps) + 1}")
             '''), requiere=["argmax"],
             pista="(temps >= 25).sum() cuenta los días. Como argmax empieza en 0, súmale 1."),
        hito("¿Qué semana fue más cálida?",
             "Divide las temperaturas en dos semanas (los primeros 7 días y los últimos 7) y compara "
             "sus promedios. Muestra cuál semana fue más cálida y la diferencia de promedios "
             "(positiva, redondeada a 1 decimal):\n\n...\nSemana más cálida: 2\nDiferencia: 2.0",
             [("22 25 27 24 21 26 28 30 29 23 22 25 31 27",
               "Máxima: 31\nMínima: 21\nPromedio: 25.7\nDías de calor: 9\nDía más caluroso: 13\n"
               "Semana más cálida: 2\nDiferencia: 2.0"),
              ("30 31 29 28 27 26 25 20 21 22 23 24 19 18",
               "Máxima: 31\nMínima: 18\nPromedio: 24.5\nDías de calor: 7\nDía más caluroso: 2\n"
               "Semana más cálida: 1\nDiferencia: 7.0")],
             NP + "temps = np.array(input().split(), dtype=int)\n" + c('''
             print(f"Máxima: {temps.max()}")
             print(f"Mínima: {temps.min()}")
             print(f"Promedio: {np.round(temps.mean(), 1)}")
             print(f"Días de calor: {(temps >= 25).sum()}")
             print(f"Día más caluroso: {np.argmax(temps) + 1}")
             semana1 = temps[:7].mean()
             semana2 = temps[7:].mean()
             if semana1 > semana2:
                 print("Semana más cálida: 1")
             else:
                 print("Semana más cálida: 2")
             print(f"Diferencia: {np.round(abs(semana1 - semana2), 1)}")
             '''), requiere=["[:7]|[0:7]"],
             pista="Los arrays se cortan como las listas: temps[:7] y temps[7:]. abs() quita el signo negativo."),
    ])

LIGA = c('''
import io
import pandas as pd
texto = """local,visitante,goles_local,goles_visitante
Rojo,Azul,3,2
Verde,Amarillo,1,1
Azul,Verde,0,2
Amarillo,Rojo,2,2
Rojo,Verde,1,0
Azul,Amarillo,3,1"""
df = pd.read_csv(io.StringIO(texto))
''') + "\n"

PROYECTO_E7 = proyecto(
    "La liga de fútbol escolar",
    "¡Terminó el torneo de fútbol entre los equipos Rojo, Azul, Verde y Amarillo! Los resultados "
    "están en un CSV (columnas: local, visitante, goles_local, goles_visitante) que el código ya "
    "carga en el DataFrame df. Tu misión: analizar el torneo y descubrir quién es el campeón.",
    [
        hito("Estadísticas del torneo",
             "Muestra cuántos partidos se jugaron y cuántos goles hubo en total:\n\n"
             "Partidos: 6\nGoles: 18\n\nConsejo: crea una columna total = goles_local + goles_visitante.",
             [("", "Partidos: 6\nGoles: 18")],
             LIGA + c('''
             df["total"] = df["goles_local"] + df["goles_visitante"]
             print(f"Partidos: {len(df)}")
             print(f"Goles: {df['total'].sum()}")
             '''), inicial=LIGA, requiere=["sum"]),
        hito("El partido más emocionante",
             "Agrega el partido con MÁS goles, con este formato:\n\n"
             "Partidos: 6\nGoles: 18\nMás goles: Rojo 3 - 2 Azul\n\n"
             "Nuevo: df.iloc[0] da la PRIMERA FILA completa, y fila[\"local\"] un dato de esa fila.",
             [("", "Partidos: 6\nGoles: 18\nMás goles: Rojo 3 - 2 Azul")],
             LIGA + c('''
             df["total"] = df["goles_local"] + df["goles_visitante"]
             print(f"Partidos: {len(df)}")
             print(f"Goles: {df['total'].sum()}")
             fila = df.sort_values("total", ascending=False).iloc[0]
             print(f"Más goles: {fila['local']} {fila['goles_local']} - {fila['goles_visitante']} {fila['visitante']}")
             '''), requiere=["sort_values|idxmax"],
             pista='Ordena por la columna total de mayor a menor y toma la primera fila con .iloc[0].'),
        hito("¿Quién es el campeón?",
             "Calcula la tabla de puntos: ganar da 3 puntos, empatar 1 y perder 0. Muestra el "
             "campeón:\n\n...\nCampeón: Rojo con 7 puntos\n\n"
             "Razona: cada partido da puntos a DOS equipos. Puedes recorrer las columnas juntas con\n"
             "for l, v, gl, gv in zip(df[\"local\"], df[\"visitante\"], df[\"goles_local\"], df[\"goles_visitante\"]):",
             [("", "Partidos: 6\nGoles: 18\nMás goles: Rojo 3 - 2 Azul\nCampeón: Rojo con 7 puntos")],
             LIGA + c('''
             df["total"] = df["goles_local"] + df["goles_visitante"]
             print(f"Partidos: {len(df)}")
             print(f"Goles: {df['total'].sum()}")
             fila = df.sort_values("total", ascending=False).iloc[0]
             print(f"Más goles: {fila['local']} {fila['goles_local']} - {fila['goles_visitante']} {fila['visitante']}")
             puntos = {}
             for l, v, gl, gv in zip(df["local"], df["visitante"], df["goles_local"], df["goles_visitante"]):
                 puntos[l] = puntos.get(l, 0)
                 puntos[v] = puntos.get(v, 0)
                 if gl > gv:
                     puntos[l] += 3
                 elif gl < gv:
                     puntos[v] += 3
                 else:
                     puntos[l] += 1
                     puntos[v] += 1
             campeon = ""
             for equipo, p in puntos.items():
                 if campeon == "" or p > puntos[campeon]:
                     campeon = equipo
             print(f"Campeón: {campeon} con {puntos[campeon]} puntos")
             '''), requiere=["for"],
             pista="Usa un diccionario equipo → puntos. En cada partido mira si ganó el local, "
                   "el visitante o empataron. Después busca el equipo con más puntos."),
    ])

# ──────────────────────────────────────────────────────────────────────────
# RETOS RELÁMPAGO (pensamiento rápido)
# 10 preguntas cortas con cuenta regresiva por etapa. Se responden escribiendo.
# `oculto` se antepone al código solo al verificar (p. ej. «import numpy as np»),
# para que en pantalla la pregunta sea corta y rápida de leer.
# ──────────────────────────────────────────────────────────────────────────
def rapida(pregunta, respuestas, codigo=None, segundos=20, oculto="", verificar=True):
    paso = escribir(pregunta, respuestas, "", codigo=codigo,
                    es_salida=bool(codigo) and verificar)
    paso.update(segundos=segundos, oculto=oculto)
    return paso


QI = "¿Qué imprime?"

RELAMPAGO_E1 = [
    rapida(QI, "13", "print(7 + 3 * 2)", 15),
    rapida(QI, "3", "print(20 // 6)", 15),
    rapida(QI, "2", "print(20 % 6)", 15),
    rapida(QI, "16", "print(2 ** 4)", 15),
    rapida(QI, "ababab", 'print("ab" * 3)', 15),
    rapida(QI, "8", "x = 5\nx = x + 3\nprint(x)", 15),
    rapida(QI, "42", 'print("4" + "2")', 15),
    rapida(QI, "8", 'print(int("7") + 1)', 15),
    rapida(QI, "2.5", "print(10 / 4)", 15),
    rapida(QI, "6", "a = 3\nb = a * 2\na = 10\nprint(b)", 20),
]

RELAMPAGO_E2 = [
    rapida(QI, "False", "print(7 % 2 == 1 and 7 > 9)", 15),
    rapida(QI, "True", "print(4 == 4.0)", 15),
    rapida(QI, "False", "x = 8\nprint(x % 3 != 2)", 15),
    rapida(QI, "False", "print(True and False)", 12),
    rapida(QI, "True", "print(not 4 > 2 or 1 == 1)", 20),
    rapida(QI, "A", 'x = 7\nif x > 5:\n    print("A")\nelse:\n    print("B")', 15),
    rapida(QI, "True", "print(10 >= 11 or 2 < 3)", 20),
    rapida(QI, "impar", 'x = 15\nif x % 2 == 0:\n    print("par")\nelse:\n    print("impar")', 20),
    rapida(QI, "False", 'print("a" == "A")', 12),
    rapida(QI, "joven", 'edad = 13\nif edad < 12:\n    print("niño")\nelif edad < 18:\n'
                        '    print("joven")\nelse:\n    print("adulto")', 20),
]

RELAMPAGO_E3 = [
    rapida("¿Cuántas líneas imprime?", ["3", "tres"], "for i in range(1, 10, 3):\n    print(i)", 15, verificar=False),
    rapida("¿Cuántos números genera range(2, 10, 2)?", "4", segundos=15),
    rapida(QI, "10", "s = 0\nfor i in range(5):\n    s += i\nprint(s)", 25),
    rapida(QI, "4", "c = 0\nwhile c < 4:\n    c += 1\nprint(c)", 15),
    rapida("¿Cuántos números imprime?", "3",
           "for i in range(10):\n    if i == 3:\n        break\n    print(i)", 20, verificar=False),
    rapida(QI, "8", "x = 1\nfor i in range(3):\n    x = x * 2\nprint(x)", 20),
    rapida(QI, "-2", "n = 10\nwhile n > 0:\n    n -= 3\nprint(n)", 25),
    rapida(QI, "60", "t = 0\nfor i in range(1, 4):\n    t += i * 10\nprint(t)", 25),
    rapida("¿Cuántos asteriscos imprime?", "6",
           'for a in range(2):\n    for b in range(3):\n        print("*")', 15, verificar=False),
    rapida(QI, "5", "x = 0\nfor i in range(1, 6, 2):\n    x = i\nprint(x)", 25),
]

RELAMPAGO_E4 = [
    rapida(QI, "5", "l = [4, 5, 6]\nprint(l[l[0] - 3])", 20),
    rapida(QI, "3", "print([1, 2, 3][-1])", 12),
    rapida(QI, "3", "print(len([7, [8, 9], 10]))", 15),
    rapida(QI, "t", 'print("python"[2])', 15),
    rapida(QI, "ol", 'print("hola"[1:3])', 15),
    rapida(QI, "True", "print(\"ana\".upper()[::-1] == \"ANA\")", 20),
    rapida(QI, "6", "print(max([3, 9, 4]) - min([3, 9, 4]))", 15),
    rapida(QI, "10", "print(sum([1, 2, 3, 4]))", 15),
    rapida(QI, "cba", 'print("abc"[::-1])', 12),
    rapida(QI, "3", 'print(len("a b c".split()))', 15),
]

RELAMPAGO_E5 = [
    rapida(QI, "12", "def f(x):\n    return x + 1\n\nprint(f(f(4)) * 2)", 25),
    rapida(QI, "12", "def d(n):\n    return n * 2\n\nprint(d(d(3)))", 20),
    rapida(QI, "6", "d = {\"a\": 1, \"b\": 2}\nd[\"a\"] = d[\"b\"] * 3\nprint(d[\"a\"])", 20),
    rapida(QI, "7", 'd = {"x": 3}\nd["x"] += 4\nprint(d["x"])', 15),
    rapida(QI, "6", "d = {\"a\": 1}\nprint(d.get(\"a\", 5) + d.get(\"z\", 5))", 20),
    rapida(QI, "2", "print(len({\"a\": 1, \"b\": 2, \"a\": 3}))", 20),
    rapida(QI, "error", 'try:\n    print(int("hola"))\nexcept ValueError:\n    print("error")', 15),
    rapida(QI, "8", "def g(a, b):\n    return a - b\n\nprint(g(10, 2))", 15),
    rapida(QI, "7", 'd = {"a": 2, "b": 5}\nt = 0\nfor v in d.values():\n    t += v\nprint(t)', 20),
    rapida(QI, "8", "try:\n    x = 5 / 0\nexcept ZeroDivisionError:\n    x = 8\nprint(x)", 20),
]

_NP = "import numpy as np\n"
RELAMPAGO_E6 = [
    rapida(QI, "[3 6 9]", "a = np.array([1, 2, 3])\nprint(a * 3)", 20, _NP),
    rapida(QI, "24", "print((np.array([2, 4, 6]) * 2).sum())", 15, _NP),
    rapida(QI, "4.0", "print(np.array([2, 4, 6]).mean())", 20, _NP),
    rapida(QI, "7", "a = np.array([5, 1, 8])\nprint(a.max() - a.min())", 15, _NP),
    rapida(QI, "[0 2 4]", "print(np.arange(0, 6, 2))", 20, _NP),
    rapida(QI, "2", "a = np.array([3, 7, 2, 9])\nprint((a > 5).sum())", 20, _NP),
    rapida(QI, "[3 4]", "a = np.array([1, 2, 3, 4])\nprint(a[a > 2])", 20, _NP),
    rapida(QI, "4", "m = np.array([[1, 2], [3, 4]])\nprint(m[1, 1])", 20, _NP),
    rapida(QI, ["(2, 3)", "(2,3)"], "print(np.array([[1, 2, 3], [4, 5, 6]]).shape)", 20, _NP),
    rapida(QI, "7", "print(len(np.arange(3, 10)))", 15, _NP),
]

_PD = "import pandas as pd\n"
RELAMPAGO_E7 = [
    rapida(QI, "18", "s = pd.Series([4, 6, 8])\nprint(s.sum())", 15, _PD),
    rapida(QI, "2.0", "s = pd.Series([4, 6, 8])\nprint(s.max() - s.mean())", 20, _PD),
    rapida(QI, "9", 's = pd.Series([5, 9], index=["a", "b"])\nprint(s["b"])', 15, _PD),
    rapida(QI, "b", 's = pd.Series([5, 9, 2], index=["a", "b", "c"])\nprint(s.idxmax())', 20, _PD),
    rapida(QI, "3", "df = pd.DataFrame({\"x\": [1, 2, 3], \"y\": [4, 5, 6]})\nprint(len(df))", 15, _PD),
    rapida(QI, ["(2, 2)", "(2,2)"], 'df = pd.DataFrame({"x": [1, 2], "y": [3, 4]})\nprint(df.shape)', 20, _PD),
    rapida(QI, "2.0", 'df = pd.DataFrame({"x": [1, 2, 3]})\nprint(df["x"].mean())', 20, _PD),
    rapida(QI, "2", 'df = pd.DataFrame({"x": [5, 1, 7]})\nprint(len(df[df["x"] > 2]))', 25, _PD),
    rapida(QI, ["[1, 2, 3]", "[1,2,3]"],
           'df = pd.DataFrame({"x": [3, 1, 2]})\nprint(df.sort_values("x")["x"].tolist())', 25, _PD),
    rapida(QI, "12", 'df = pd.DataFrame({"x": [1, 2, 3]})\ndf["y"] = df["x"] * 2\nprint(df["y"].sum())', 25, _PD),
]

# ──────────────────────────────────────────────────────────────────────────
# DESAFÍOS DEL DÍA
# Un problema de razonamiento por día. Cada desafío indica desde qué etapa se
# puede resolver (solo usa lo aprendido hasta ella).
# ──────────────────────────────────────────────────────────────────────────
def desafio(id_, etapa, titulo, enunciado, pruebas, solucion, inicial="", requiere=(), pista=""):
    paso = programa(enunciado, pruebas, solucion, inicial, requiere, pista)
    paso.update(id=id_, etapa=etapa, titulo=titulo, razon=True)
    return paso


_TIENDA = c('''
import pandas as pd
df = pd.DataFrame({"producto": ["lápiz", "cuaderno", "regla", "goma"],
                   "precio": [2, 5, 3, 1],
                   "stock": [0, 10, 0, 25]})
''') + "\n"
_LECTORES = c('''
import pandas as pd
df = pd.DataFrame({"nombre": ["Ana", "Leo", "Mia", "Teo", "Sol"],
                   "libros": [5, 12, 8, 10, 3]})
''') + "\n"
_CURSOS = c('''
import pandas as pd
df = pd.DataFrame({"alumno": ["Ana", "Leo", "Mia", "Teo", "Sol", "Max", "Lía"],
                   "curso": ["A", "A", "B", "B", "C", "C", "C"],
                   "nota": [8, 6, 9, 10, 7, 7, 8]})
''') + "\n"

DESAFIOS = [
    # ── Etapa 1: operaciones, variables e input ──────────────────────────
    desafio("d01", 1, "¡Pizza para todos!",
            "Organizas una fiesta. Pide (con input) cuántas PERSONAS van y después cuántas PORCIONES come "
            "cada una. Cada pizza trae 8 porciones. Muestra cuántas pizzas hay que pedir para que nadie se "
            "quede sin comer.\n\nRegla: si sobran porciones, igual hay que pedir UNA PIZZA MÁS (no se "
            "puede pedir media pizza). ¡Hazlo sin usar if!\n\n"
            "Ejemplo: 5 personas que comen 3 porciones = 15 porciones. 1 pizza (8 porciones) no alcanza; "
            "2 pizzas (16 porciones) sí. Debe aparecer:\n\nPizzas: 2",
            [("5\n3", "Pizzas: 2"), ("4\n2", "Pizzas: 1"), ("3\n3", "Pizzas: 2"), ("1\n1", "Pizzas: 1"),
             ("6\n4", "Pizzas: 3")],
            'personas = int(input())\nporciones = int(input())\ntotal = personas * porciones\n'
            'print(f"Pizzas: {(total + 7) // 8}")',
            pista="Ojo: round() redondea al MÁS CERCANO (9 / 8 = 1.125 → 1), pero aquí hay que redondear "
                  "SIEMPRE hacia arriba (9 porciones necesitan 2 pizzas). Truco sin if: (total + 7) // 8."),
    desafio("d02", 1, "El reloj digital",
            "Un reloj guarda cuántos MINUTOS pasaron desde la medianoche. Pide ese número y muestra "
            "la hora así:\n\nSon las 2 horas y 15 minutos\n\n(para 135 minutos)",
            [("135", "Son las 2 horas y 15 minutos"), ("60", "Son las 1 horas y 0 minutos"),
             ("1439", "Son las 23 horas y 59 minutos"), ("5", "Son las 0 horas y 5 minutos")],
            'm = int(input())\nprint(f"Son las {m // 60} horas y {m % 60} minutos")',
            pista="// da las horas completas y % los minutos que sobran."),
    desafio("d03", 1, "El cambio exacto",
            "Una máquina expendedora da el vuelto con monedas de 50, 20, 10, 5 y 1, usando la MENOR "
            "cantidad posible. Pide el vuelto y muestra cuántas monedas de cada una:\n\n"
            "50: 1\n20: 1\n10: 0\n5: 1\n1: 2\n\n(para 77)",
            [("77", "50: 1\n20: 1\n10: 0\n5: 1\n1: 2"), ("100", "50: 2\n20: 0\n10: 0\n5: 0\n1: 0"),
             ("38", "50: 0\n20: 1\n10: 1\n5: 1\n1: 3")],
            c('''
            v = int(input())
            print(f"50: {v // 50}")
            v = v % 50
            print(f"20: {v // 20}")
            v = v % 20
            print(f"10: {v // 10}")
            v = v % 10
            print(f"5: {v // 5}")
            print(f"1: {v % 5}")
            '''),
            pista="Empieza por la moneda más grande: v // 50 monedas, y lo que sobra es v % 50. Repite con 20, 10..."),

    # ── Etapa 2: decisiones ─────────────────────────────────────────────
    desafio("d04", 2, "Detective de triángulos",
            "Pide los 3 lados de un triángulo (un input por lado) y muestra SOLO la palabra de su tipo: "
            "Equilátero (3 lados iguales), Isósceles (2 iguales) o Escaleno (todos distintos).\n"
            "¡Ojo! Si un lado es mayor o igual que la suma de los otros dos, no se puede armar el "
            "triángulo: muestra No es triángulo\n\nEjemplo: 3, 4 y 5 → Escaleno · 1, 2 y 5 → No es triángulo",
            [("3\n3\n3", "Equilátero"), ("3\n3\n5", "Isósceles"), ("3\n4\n5", "Escaleno"),
             ("1\n2\n5", "No es triángulo"), ("5\n3\n3", "Isósceles"), ("2\n2\n4", "No es triángulo")],
            c('''
            a = int(input())
            b = int(input())
            c = int(input())
            if a + b <= c or a + c <= b or b + c <= a:
                print("No es triángulo")
            elif a == b and b == c:
                print("Equilátero")
            elif a == b or b == c or a == c:
                print("Isósceles")
            else:
                print("Escaleno")
            '''),
            pista="Revisa primero si NO es triángulo; después de mayor a menor cantidad de lados iguales."),
    desafio("d05", 2, "Piedra, papel o tijera",
            "Pide la jugada del jugador 1 y del jugador 2 (piedra, papel o tijera, en minúsculas). "
            "Muestra: Gana jugador 1, Gana jugador 2 o Empate.\n"
            "Recuerda: piedra gana a tijera, tijera gana a papel y papel gana a piedra.",
            [("piedra\ntijera", "Gana jugador 1"), ("tijera\npiedra", "Gana jugador 2"),
             ("papel\npapel", "Empate"), ("papel\npiedra", "Gana jugador 1"),
             ("tijera\npapel", "Gana jugador 1"), ("papel\ntijera", "Gana jugador 2")],
            c('''
            j1 = input()
            j2 = input()
            if j1 == j2:
                print("Empate")
            elif (j1 == "piedra" and j2 == "tijera") or (j1 == "tijera" and j2 == "papel") or (j1 == "papel" and j2 == "piedra"):
                print("Gana jugador 1")
            else:
                print("Gana jugador 2")
            '''),
            pista="Hay 3 formas de que gane el jugador 1. Si no es empate y no gana el 1, gana el 2."),
    desafio("d06", 2, "Notas con letras",
            "En algunos países las notas van con letras. Pide una nota de 0 a 100 y muestra:\n"
            "90 o más → A · 80 a 89 → B · 70 a 79 → C · 60 a 69 → D · menos de 60 → F\n"
            "Si la nota es menor que 0 o mayor que 100 muestra: Nota inválida",
            [("95", "A"), ("90", "A"), ("89", "B"), ("70", "C"), ("65", "D"), ("59", "F"),
             ("101", "Nota inválida"), ("-5", "Nota inválida")],
            c('''
            n = int(input())
            if n < 0 or n > 100:
                print("Nota inválida")
            elif n >= 90:
                print("A")
            elif n >= 80:
                print("B")
            elif n >= 70:
                print("C")
            elif n >= 60:
                print("D")
            else:
                print("F")
            '''),
            pista="Primero descarta las notas inválidas y después usa elif de la nota más alta a la más baja."),

    # ── Etapa 3: bucles ─────────────────────────────────────────────────
    desafio("d07", 3, "Cazador de primos",
            "Un número es PRIMO si es mayor que 1 y solo se puede dividir exactamente entre 1 y "
            "entre sí mismo (7 es primo; 9 no, porque 9 % 3 == 0). Pide un número y muestra Primo o No primo.",
            [("2", "Primo"), ("7", "Primo"), ("9", "No primo"), ("1", "No primo"), ("13", "Primo"),
             ("15", "No primo"), ("97", "Primo")],
            c('''
            n = int(input())
            es_primo = n >= 2
            for d in range(2, n):
                if n % d == 0:
                    es_primo = False
                    break
            if es_primo:
                print("Primo")
            else:
                print("No primo")
            '''),
            pista="Prueba dividir entre 2, 3, ..., n-1. Si alguna división da resto 0, no es primo."),
    desafio("d08", 3, "Suma de dígitos",
            "Pide un número entero positivo y muestra la suma de sus dígitos (para 123: 1 + 2 + 3 = 6).\n"
            "Pista de matemáticas: n % 10 da el último dígito y n // 10 lo quita.",
            [("123", "6"), ("9", "9"), ("1005", "6"), ("99999", "45")],
            'n = int(input())\ns = 0\nwhile n > 0:\n    s += n % 10\n    n = n // 10\nprint(s)',
            pista="Repite mientras n > 0: suma n % 10 y después haz n = n // 10."),
    desafio("d09", 3, "FizzBuzz",
            "El juego clásico de los programadores. Pide un número n y muestra los números del 1 al n, "
            "pero cambiando:\n• los múltiplos de 3 por Fizz\n• los múltiplos de 5 por Buzz\n"
            "• los múltiplos de 3 y 5 a la vez por FizzBuzz",
            [("5", "1\n2\nFizz\n4\nBuzz"),
             ("15", "1\n2\nFizz\n4\nBuzz\nFizz\n7\n8\nFizz\nBuzz\n11\nFizz\n13\n14\nFizzBuzz")],
            c('''
            n = int(input())
            for i in range(1, n + 1):
                if i % 15 == 0:
                    print("FizzBuzz")
                elif i % 3 == 0:
                    print("Fizz")
                elif i % 5 == 0:
                    print("Buzz")
                else:
                    print(i)
            '''),
            pista="El orden importa: revisa primero si es múltiplo de 3 Y de 5 (o sea, de 15)."),

    # ── Etapa 4: listas y textos ────────────────────────────────────────
    desafio("d10", 4, "Contador de vocales",
            "Pide una frase y muestra cuántas vocales tiene (solo el número). Cuentan las mayúsculas, "
            "las minúsculas y también las que llevan tilde: á, é, í, ó, ú.\n\n"
            "Ejemplo: «Hola Mundo» → 4",
            [("Hola Mundo", "4"), ("Python", "1"), ("MURCIÉLAGO", "5"), ("rtx", "0")],
            'frase = input().lower()\nc = 0\nfor letra in frase:\n    if letra in "aeiouáéíóú":\n        c += 1\nprint(c)',
            pista="Pasa la frase a minúsculas y revisa cada letra con: if letra in \"aeiouáéíóú\""),
    desafio("d11", 4, "El segundo mejor",
            "Pide varios números en UNA línea separados por espacios y muestra el SEGUNDO número más "
            "grande, sin contar repetidos (en 4 9 2 9 7 el mayor es 9 y el segundo es 7). Si todos son "
            "iguales muestra: No hay",
            [("4 9 2 9 7", "7"), ("1 2", "1"), ("5 5 5", "No hay"), ("10 3 8", "8")],
            c('''
            nums = []
            for x in input().split():
                nums.append(int(x))
            mayor = max(nums)
            segundo = "No hay"
            for n in nums:
                if n < mayor and (segundo == "No hay" or n > segundo):
                    segundo = n
            print(segundo)
            '''),
            pista="Encuentra el mayor con max(). El segundo es el más grande de los que son MENORES que el mayor."),
    desafio("d12", 4, "Iniciales",
            "Pide un nombre completo y muestra sus iniciales en mayúsculas, cada una con un punto:\n\n"
            "A.M.L.\n\n(para: Ana María López)",
            [("Ana María López", "A.M.L."), ("juan perez", "J.P."), ("Sol", "S.")],
            'r = ""\nfor p in input().split():\n    r += p[0].upper() + "."\nprint(r)',
            pista="Separa el nombre con split() y toma la primera letra de cada palabra: p[0]."),

    # ── Etapa 5: funciones, diccionarios y errores ──────────────────────
    desafio("d13", 5, "La palabra favorita",
            "Pide una frase y muestra la palabra que más se repite, escrita en minúsculas («Hola» y "
            "«hola» cuentan como la misma). Si hay empate, muestra la que apareció primero.\n\n"
            "Ejemplo: «el sol y el mar y el cielo» → el",
            [("el sol y el mar y el cielo", "el"), ("Hola hola mundo", "hola"), ("a b c", "a"),
             ("uno dos dos uno tres", "uno")],
            c('''
            cuenta = {}
            for p in input().lower().split():
                cuenta[p] = cuenta.get(p, 0) + 1
            mejor = ""
            for p, n in cuenta.items():
                if mejor == "" or n > cuenta[mejor]:
                    mejor = p
            print(mejor)
            '''),
            pista="Cuenta cada palabra en un diccionario. Al buscar la mayor usa > (no >=) para quedarte con la primera."),
    desafio("d14", 5, "Calculadora a prueba de errores",
            "Pide un número, un operador (+, -, * o /) y otro número, uno por línea. Crea una función "
            "calcular(a, op, b) y muestra el resultado. Casos especiales:\n"
            "• dividir entre 0 → No se puede dividir entre 0\n• otro operador → Operador inválido\n"
            "• si un número no es número → Datos inválidos\n\nEjemplo: 7, + y 3 → debe aparecer: 10",
            [("7\n+\n3", "10"), ("7\n/\n2", "3.5"), ("8\n/\n0", "No se puede dividir entre 0"),
             ("siete\n+\n3", "Datos inválidos"), ("4\n%\n2", "Operador inválido"), ("6\n*\n7", "42")],
            c('''
            def calcular(a, op, b):
                if op == "+":
                    return a + b
                if op == "-":
                    return a - b
                if op == "*":
                    return a * b
                if op == "/":
                    if b == 0:
                        return "No se puede dividir entre 0"
                    return a / b
                return "Operador inválido"

            try:
                a = int(input())
                op = input()
                b = int(input())
                print(calcular(a, op, b))
            except ValueError:
                print("Datos inválidos")
            '''), requiere=["def", "try"],
            pista="Envuelve los int(input()) con try/except ValueError. La función decide qué hacer con cada operador."),
    desafio("d15", 5, "El inventario del aula",
            "Pide un número n y luego n líneas «producto cantidad» (un producto puede repetirse: se suman). "
            "Al final pide el nombre de un producto y muestra cuántos hay:\n\nlapiz: 8\n\n"
            "Si no existe muestra, por ejemplo: compas: no hay",
            [("3\nlapiz 5\ngoma 2\nlapiz 3\nlapiz", "lapiz: 8"), ("2\nregla 1\ngoma 4\ncompas", "compas: no hay"),
             ("1\ngoma 4\ngoma", "goma: 4")],
            c('''
            n = int(input())
            inventario = {}
            for i in range(n):
                producto, cantidad = input().split()
                inventario[producto] = inventario.get(producto, 0) + int(cantidad)
            buscado = input()
            if buscado in inventario:
                print(f"{buscado}: {inventario[buscado]}")
            else:
                print(f"{buscado}: no hay")
            '''),
            pista="Un diccionario producto → cantidad. Para sumar: inventario.get(producto, 0) + cantidad."),

    # ── Etapa 6: NumPy ──────────────────────────────────────────────────
    desafio("d16", 6, "¿Sube o baja?",
            "Pide temperaturas en UNA línea (separadas por espacios). Muestra cuántas veces SUBIÓ la "
            "temperatura respecto al día anterior y cuál fue la mayor subida (siempre habrá al menos una):\n\n"
            "Subidas: 3\nMayor subida: 5\n\n(para 20 22 21 25 30)\n"
            "Idea: t[1:] son los días desde el segundo y t[:-1] los días hasta el penúltimo.",
            [("20 22 21 25 30", "Subidas: 3\nMayor subida: 5"), ("15 15 18 16", "Subidas: 1\nMayor subida: 3")],
            NP + 't = np.array(input().split(), dtype=int)\ncambios = t[1:] - t[:-1]\n'
                 'print(f"Subidas: {(cambios > 0).sum()}")\nprint(f"Mayor subida: {cambios.max()}")',
            inicial=NP + "t = np.array(input().split(), dtype=int)\n",
            pista="cambios = t[1:] - t[:-1] da cuánto cambió cada día. Cuenta los positivos y busca el máximo."),
    desafio("d17", 6, "Tabla de multiplicar en un segundo",
            "Pide un número n y muestra su tabla del 1 al 10 en UN solo array, sin usar for:\n\n"
            "[ 3  6  9 12 15 18 21 24 27 30]\n\n(para 3)",
            [("3", "[ 3  6  9 12 15 18 21 24 27 30]"), ("10", "[ 10  20  30  40  50  60  70  80  90 100]")],
            NP + "n = int(input())\nprint(np.arange(1, 11) * n)", inicial=NP, requiere=["arange|array"],
            pista="np.arange(1, 11) es [1 2 ... 10]; multiplícalo por n."),
    desafio("d18", 6, "Las ventas de la semana",
            "La tienda escolar anotó las ventas de 7 días en UNA línea. Muestra el total, el mejor día "
            "(del 1 al 7) y cuántos días se vendió MÁS que el promedio:\n\n"
            "Total: 280\nMejor día: 7\nDías sobre el promedio: 3",
            [("10 20 30 40 50 60 70", "Total: 280\nMejor día: 7\nDías sobre el promedio: 3"),
             ("5 5 5 5 5 5 50", "Total: 80\nMejor día: 7\nDías sobre el promedio: 1"),
             ("9 1 1 1 1 1 1", "Total: 15\nMejor día: 1\nDías sobre el promedio: 1")],
            NP + 'v = np.array(input().split(), dtype=int)\nprint(f"Total: {v.sum()}")\n'
                 'print(f"Mejor día: {np.argmax(v) + 1}")\nprint(f"Días sobre el promedio: {(v > v.mean()).sum()}")',
            inicial=NP + "v = np.array(input().split(), dtype=int)\n",
            pista="np.argmax(v) da la posición del mayor (desde 0). (v > v.mean()).sum() cuenta días."),

    # ── Etapa 7: Pandas ─────────────────────────────────────────────────
    desafio("d19", 7, "Los mejores lectores",
            "La biblioteca anotó cuántos libros leyó cada estudiante (ya está en df). Muestra la lista "
            "con los nombres de los 3 que más leyeron, de mayor a menor:\n\n['Leo', 'Teo', 'Mia']",
            [("", "['Leo', 'Teo', 'Mia']")],
            _LECTORES + 'print(df.sort_values("libros", ascending=False)["nombre"].tolist()[:3])',
            inicial=_LECTORES, requiere=["sort_values"],
            pista="Ordena de mayor a menor, toma la columna nombre como lista y quédate con los 3 primeros: [:3]."),
    desafio("d20", 7, "El curso estrella",
            "En df están las notas de estudiantes de tres cursos. Muestra el curso con el MEJOR "
            "promedio y ese promedio redondeado a 1 decimal:\n\nCurso: B\nPromedio: 9.5",
            [("", "Curso: B\nPromedio: 9.5")],
            _CURSOS + 'promedios = df.groupby("curso")["nota"].mean()\n'
                      'print(f"Curso: {promedios.idxmax()}")\nprint(f"Promedio: {round(promedios.max(), 1)}")',
            inicial=_CURSOS, requiere=["groupby"],
            pista='promedios = df.groupby("curso")["nota"].mean() y después .idxmax() y .max().'),
    desafio("d21", 7, "Inventario de la papelería",
            "En df están los productos con su precio y su stock. Muestra la lista de productos "
            "AGOTADOS (stock 0) y el valor total del inventario (precio × stock de cada uno, sumado):\n\n"
            "Agotados: ['lápiz', 'regla']\nValor total: 75",
            [("", "Agotados: ['lápiz', 'regla']\nValor total: 75")],
            _TIENDA + 'agotados = df[df["stock"] == 0]["producto"].tolist()\nprint(f"Agotados: {agotados}")\n'
                      'print(f"Valor total: {(df[\'precio\'] * df[\'stock\']).sum()}")',
            inicial=_TIENDA, requiere=["=="],
            pista='Filtra con df[df["stock"] == 0]. Para el valor: (df["precio"] * df["stock"]).sum().'),
]

# ──────────────────────────────────────────────────────────────────────────
# SECCIÓN 8 · math y random (biblioteca estándar: no hay que instalar nada)
# ──────────────────────────────────────────────────────────────────────────
E8 = [
    leccion("e8l1", "Módulos: la caja de herramientas math", [
        info("¿Qué es un módulo?",
             "Python trae muchos MÓDULOS: cajas de herramientas listas para usar. Se cargan con import. "
             "El módulo math tiene funciones matemáticas como la raíz cuadrada (sqrt) y el número pi.",
             c('''
             import math
             print(math.sqrt(25))
             print(math.pi)
             ''')),
        info("Redondear hacia arriba o hacia abajo",
             "math.ceil redondea SIEMPRE hacia arriba y math.floor SIEMPRE hacia abajo. "
             "¡Con ceil el problema de las pizzas se resuelve en una línea!",
             c('''
             import math
             print(math.ceil(2.1))
             print(math.floor(2.9))
             print(math.ceil(15 / 8))
             ''')),
        escribir("¿Qué imprime?", "7.0", "La raíz cuadrada de 49 es 7; sqrt siempre da un número decimal.",
                 codigo="import math\nprint(math.sqrt(49))", es_salida=True),
        escribir("¿Qué imprime?", "4", "7 / 2 = 3.5 y ceil lo sube a 4.",
                 codigo="import math\nprint(math.ceil(7 / 2))", es_salida=True),
        opcion("¿Qué imprime?", ["2 2", "3 2", "2 1", "3 1"], 0,
               "2.0 ya es un número entero: ni ceil ni floor tienen nada que subir o bajar.",
               codigo="import math\nprint(math.ceil(2.0), math.floor(2.0))", razon=True, es_salida=True),
        escribir("Razona: ¿qué imprime?", "10", "floor(9.99) baja a 9 y ceil(0.01) sube a 1: 9 + 1 = 10.",
                 codigo="import math\nprint(math.floor(9.99) + math.ceil(0.01))", razon=True, es_salida=True),
        programa("Pizzas con math: pide (con input) cuántas personas van y después cuántas porciones come "
                 "cada una. Cada pizza trae 8 porciones; si sobran porciones hay que pedir una pizza más. "
                 "Usa math.ceil para calcularlo.\n\nEjemplo: 5 personas y 3 porciones (15 porciones) → "
                 "debe aparecer:\nPizzas: 2",
                 [("5\n3", "Pizzas: 2"), ("4\n2", "Pizzas: 1"), ("6\n4", "Pizzas: 3")],
                 'import math\npersonas = int(input())\nporciones = int(input())\n'
                 'print(f"Pizzas: {math.ceil(personas * porciones / 8)}")',
                 inicial="import math\n", requiere=["ceil"],
                 pista="math.ceil(porciones_totales / 8) redondea hacia arriba."),
    ]),

    leccion("e8l2", "Más poderes de math", [
        info("Funciones útiles",
             "math.factorial(n) multiplica 1 × 2 × ... × n y math.gcd(a, b) da el máximo común divisor.",
             c('''
             import math
             print(math.factorial(5))
             print(math.gcd(12, 18))
             ''')),
        info("Círculos con pi",
             "El área de un círculo es pi × radio². round(numero, 2) deja 2 decimales.",
             c('''
             import math
             radio = 3
             area = math.pi * radio ** 2
             print(round(area, 2))
             ''')),
        escribir("¿Qué imprime?", "24", "4! = 1 × 2 × 3 × 4 = 24.",
                 codigo="import math\nprint(math.factorial(4))", es_salida=True),
        escribir("¿Qué imprime?", "4", "El número más grande que divide a 8 y a 12 es 4.",
                 codigo="import math\nprint(math.gcd(8, 12))", es_salida=True),
        escribir("¿Qué imprime?", "3.14", "pi vale 3.14159... y round lo deja con 2 decimales.",
                 codigo="import math\nprint(round(math.pi, 2))", es_salida=True),
        opcion("Razona: ¿qué imprime?", ["-2", "-3", "2", "-2.5"], 1,
               "floor siempre baja: el entero inmediatamente menor que -2.5 es -3.",
               codigo="import math\nprint(math.floor(-2.5))", razon=True, es_salida=True),
        programa("Pide el radio de un círculo (número entero) y muestra su área redondeada a 2 decimales "
                 "así:\n\nÁrea: 28.27\n\n(para radio 3). Usa math.pi.",
                 [("3", "Área: 28.27"), ("1", "Área: 3.14"), ("10", "Área: 314.16")],
                 'import math\nr = int(input())\nprint(f"Área: {round(math.pi * r ** 2, 2)}")',
                 inicial="import math\n", requiere=["pi"],
                 pista="round(math.pi * r ** 2, 2)"),
    ]),

    leccion("e8l3", "random: el azar en tus programas", [
        info("Números al azar",
             "El módulo random elige cosas al azar. random.randint(1, 6) da un entero del 1 al 6 "
             "(¡incluye el 6!) y random.choice(lista) elige un elemento de la lista.",
             c('''
             import random
             print(random.randint(1, 6))
             print(random.choice(["piedra", "papel", "tijera"]))
             ''')),
        info("La semilla: azar que se repite",
             "random.seed(número) fija la «semilla» del azar: con la misma semilla salen siempre los "
             "mismos resultados. Así puedes repetir un experimento (y la app puede comprobar tu programa).",
             c('''
             import random
             random.seed(5)
             print(random.randint(1, 100))
             random.seed(5)
             print(random.randint(1, 100))
             ''')),
        opcion("¿Qué código simula lanzar una moneda (0 = cara, 1 = sello)?",
               ["random.randint(0, 1)", "random.randint(0, 2)", "random.choice(1)", "random.randint(1)"], 0,
               "randint incluye los dos extremos: (0, 1) da 0 o 1. Con (0, 2) también podría salir 2.",
               opciones_codigo=True),
        opcion("Un juego usa random.seed(7) al empezar y después ubica a los enemigos con randint. "
               "¿Qué pasa cada vez que se abre el juego?",
               ["Los enemigos aparecen siempre en los mismos lugares", "Los enemigos aparecen en lugares distintos",
                "Aparecen 7 enemigos", "El juego da un error"], 0,
               "Con la misma semilla, randint da la misma secuencia de números en cada partida.", razon=True),
        escribir("Razona: ¿qué imprime?", "True",
                 "Las dos veces se usa la semilla 1, así que a y b son el mismo número.",
                 codigo=c('''
                 import random
                 random.seed(1)
                 a = random.randint(1, 10)
                 random.seed(1)
                 b = random.randint(1, 10)
                 print(a == b)
                 '''), razon=True, es_salida=True),
        programa('Ya existe nombres = ["Ana", "Leo", "Mia", "Teo"].\n'
                 "Pide un número (la semilla), úsalo con random.seed y después muestra UN nombre elegido "
                 "con random.choice(nombres) (solo el nombre).",
                 [("1", "Leo"), ("2", "Ana"), ("5", "Mia")],
                 'import random\nnombres = ["Ana", "Leo", "Mia", "Teo"]\nrandom.seed(int(input()))\n'
                 'print(random.choice(nombres))',
                 inicial='import random\nnombres = ["Ana", "Leo", "Mia", "Teo"]\n', requiere=["seed", "choice"],
                 pista="random.seed(int(input())) y luego print(random.choice(nombres))"),
    ], minutos=4),

    leccion("e8l4", "Juegos de azar", [
        info("Mezclar y sacar sin repetir",
             "random.shuffle(lista) mezcla la lista (como barajar cartas). "
             "random.sample(lista, k) saca k elementos distintos, sin repetir.",
             c('''
             import random
             cartas = ["A", "2", "3", "4"]
             random.shuffle(cartas)
             print(cartas)
             print(random.sample(range(1, 50), 6))
             ''')),
        info("Simular muchas veces",
             "Con un bucle puedes simular cientos de tiradas en un segundo y contar resultados.",
             c('''
             import random
             seis = 0
             for i in range(600):
                 if random.randint(1, 6) == 6:
                     seis += 1
             print(seis, "seis en 600 tiradas")
             ''')),
        escribir("Razona: ¿qué imprime?", ["[1, 2, 3]", "[1,2,3]"],
                 "shuffle cambia el ORDEN pero no los elementos; al ordenarlos vuelven a ser 1, 2, 3.",
                 codigo="import random\nl = [1, 2, 3]\nrandom.shuffle(l)\nprint(sorted(l))", razon=True, es_salida=True),
        escribir("Razona: ¿qué imprime?", ["[4, 4, 7]", "[4,4,7]"],
                 "sample no repite POSICIONES de la lista. Como la lista ya trae dos 4, salen los dos. Ordenados: [4, 4, 7].",
                 codigo="import random\nprint(sorted(random.sample([4, 7, 4], 3)))", razon=True, es_salida=True),
        opcion("Quieres sortear 3 premios entre 30 estudiantes y nadie puede ganar dos. ¿Qué usas?",
               ["random.sample(estudiantes, 3)", "random.choice(estudiantes) tres veces",
                "random.shuffle(3)", "random.randint(1, 3)"], 0,
               "choice tres veces podría elegir a la misma persona; sample saca 3 personas distintas.",
               opciones_codigo=True, razon=True),
        programa("Pide una semilla y después un número n. Usa random.seed con la semilla y tira un dado "
                 "n veces con random.randint(1, 6). Muestra cuántas veces salió 6 así:\n\nSeis: 2\n\n"
                 "(para semilla 1 y n = 20)",
                 [("1\n20", "Seis: 2"), ("2\n30", "Seis: 5"), ("3\n12", "Seis: 1")],
                 c('''
                 import random
                 random.seed(int(input()))
                 n = int(input())
                 seis = 0
                 for i in range(n):
                     if random.randint(1, 6) == 6:
                         seis += 1
                 print(f"Seis: {seis}")
                 '''), inicial="import random\n", requiere=["randint"],
                 pista="Primero random.seed, después un for de n vueltas con un contador."),
    ]),

    leccion("e8l5", "Formas de importar", [
        info("from ... import ...",
             "Con from math import sqrt traes solo sqrt y lo usas sin escribir «math.». "
             "Con import random as rd le pones un apodo al módulo.",
             c('''
             from math import sqrt, pi
             import random as rd
             print(sqrt(16))
             print(round(pi, 3))
             print(rd.randint(1, 3))
             ''')),
        info("Python trae baterías incluidas",
             "Python incluye más de 200 módulos: math, random, time, datetime, json, os... "
             "En las próximas secciones aprenderás time, datetime y json.", None),
        escribir("¿Qué imprime?", "9.0", "sqrt se importó directamente, así que se usa sin «math.».",
                 codigo="from math import sqrt\nprint(sqrt(81))", es_salida=True),
        opcion("Si escribes import random as rd, ¿cómo pides un número del 1 al 6?",
               ["rd.randint(1, 6)", "random.randint(1, 6)", "randint(1, 6)", "rd(1, 6)"], 0,
               "El apodo reemplaza al nombre del módulo: rd.randint.", opciones_codigo=True),
        escribir("Razona: este código da un error. ¿Cómo se llama ese error?", ["NameError"],
                 "Se importó math, pero sqrt no se trajo suelto: había que escribir math.sqrt(4).",
                 codigo="import math\nprint(sqrt(4))", razon=True),
        programa("Pide los dos catetos de un triángulo rectángulo (primero a, después b) y muestra la "
                 "hipotenusa (raíz de a² + b²) redondeada a 2 decimales. Usa from math import sqrt.\n\n"
                 "Ejemplo: 3 y 4 → debe aparecer:\nHipotenusa: 5.0",
                 [("3\n4", "Hipotenusa: 5.0"), ("1\n1", "Hipotenusa: 1.41"), ("5\n12", "Hipotenusa: 13.0")],
                 'from math import sqrt\na = int(input())\nb = int(input())\n'
                 'print(f"Hipotenusa: {round(sqrt(a ** 2 + b ** 2), 2)}")',
                 requiere=["from math import"]),
    ], minutos=3),
]

EXAMEN_E8 = [
    escribir("¿Qué imprime?", "4", "10 / 3 = 3.33... y ceil lo sube a 4.",
             codigo="import math\nprint(math.ceil(10 / 3))", es_salida=True),
    escribir("¿Qué imprime?", "10.0", "sqrt(16) = 4.0 y 3! = 6: 4.0 + 6 = 10.0.",
             codigo="import math\nprint(math.sqrt(16) + math.factorial(3))", razon=True, es_salida=True),
    opcion("¿Qué número NUNCA puede imprimir este código?", ["2", "5", "7", "8"], 3,
           "El primer randint por 2 da 2, 4 o 6, y se le suma 0 o 1. El máximo posible es 6 + 1 = 7.",
           codigo="import random\nprint(random.randint(1, 3) * 2 + random.randint(0, 1))", razon=True),
    escribir("¿Qué imprime?", "True", "random.random() siempre da un decimal desde 0 (incluido) hasta 1 (sin incluir).",
             codigo="import random\nrandom.seed(7)\nx = random.random()\nprint(0 <= x < 1)", razon=True, es_salida=True),
    programa("Pide cuántos estudiantes hay y después cuántos caben en cada grupo. Muestra cuántos grupos "
             "hacen falta (solo el número; si sobran estudiantes, se arma un grupo más). Usa math.ceil.\n\n"
             "Ejemplo: 30 estudiantes en grupos de 4 → 8",
             [("30\n4", "8"), ("12\n3", "4"), ("1\n5", "1")],
             "import math\nn = int(input())\ng = int(input())\nprint(math.ceil(n / g))", requiere=["ceil"]),
    programa("Pide una semilla, úsala con random.seed y mezcla la lista [1, 2, 3, 4, 5] con random.shuffle. "
             "Muestra la lista mezclada con print.",
             [("1", "[3, 4, 5, 1, 2]"), ("2", "[3, 2, 4, 5, 1]")],
             "import random\nrandom.seed(int(input()))\nl = [1, 2, 3, 4, 5]\nrandom.shuffle(l)\nprint(l)",
             requiere=["shuffle"]),
]

# ──────────────────────────────────────────────────────────────────────────
# SECCIÓN 9 · time y datetime
# ──────────────────────────────────────────────────────────────────────────
DIAS_ES = '["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]'
E9 = [
    leccion("e9l1", "time: esperar y medir", [
        info("Pausas",
             "El módulo time maneja el tiempo. time.sleep(segundos) pausa el programa: "
             "¡perfecto para cuentas regresivas!",
             c('''
             import time
             for i in range(3, 0, -1):
                 print(i)
                 time.sleep(0.5)
             print("¡Ya!")
             ''')),
        info("Medir cuánto tarda algo",
             "time.time() da los segundos que pasaron desde el 1 de enero de 1970. Si lo guardas antes "
             "y después de algo y restas, sabes cuánto tardó.",
             c('''
             import time
             inicio = time.time()
             time.sleep(0.3)
             fin = time.time()
             print(round(fin - inicio, 1), "segundos")
             ''')),
        escribir("¿Cuántos segundos tarda este programa, como mínimo?", ["2", "2.0", "dos"],
                 "Son 4 vueltas de 0.5 segundos: 4 × 0.5 = 2.",
                 codigo="import time\nfor i in range(4):\n    time.sleep(0.5)", razon=True),
        escribir("Razona: ¿qué imprime?", "True",
                 "Entre inicio y el final pasaron al menos 0.2 segundos por el sleep.",
                 codigo="import time\ninicio = time.time()\ntime.sleep(0.2)\nprint(time.time() - inicio >= 0.2)",
                 razon=True, es_salida=True),
        opcion("¿Qué muestra este programa?",
               ["Cuántos segundos tardó la persona en escribir y pulsar Enter", "La hora actual",
                "Los segundos que pasaron desde 1970", "Siempre 0"], 0,
               "time.time() se guarda antes y después del input(): la resta es lo que se esperó a la persona.",
               codigo="import time\ninicio = time.time()\ninput()\nfin = time.time()\nprint(round(fin - inicio))",
               razon=True),
        programa("Cuenta regresiva: pide un número n y muestra los números de n hasta 1 (uno por línea), "
                 "haciendo una pausa de 0.1 segundos con time.sleep después de cada uno. Al final muestra "
                 "¡Despegue!\n\nEjemplo para 3:\n3\n2\n1\n¡Despegue!",
                 [("3", "3\n2\n1\n¡Despegue!"), ("1", "1\n¡Despegue!")],
                 'import time\nn = int(input())\nfor i in range(n, 0, -1):\n    print(i)\n    time.sleep(0.1)\n'
                 'print("¡Despegue!")', inicial="import time\n", requiere=["sleep"]),
    ], minutos=3),

    leccion("e9l2", "Cronómetros", [
        info("Minutos y segundos",
             "divmod(a, b) da dos resultados a la vez: a // b y a % b.",
             c('''
             minutos, segundos = divmod(125, 60)
             print(minutos, segundos)
             ''')),
        info("Rellenar con ceros",
             "En una f-string, {n:02d} muestra el número con al menos 2 cifras, rellenando con ceros: "
             "así los relojes muestran 02:05 en vez de 2:5.",
             c('''
             m, s = 2, 5
             print(f"{m:02d}:{s:02d}")
             print(f"{7:03d}")
             ''')),
        escribir("¿Qué imprime?", "02:05", "divmod(125, 60) da 2 y 5, y :02d los muestra con 2 cifras.",
                 codigo='m, s = divmod(125, 60)\nprint(f"{m:02d}:{s:02d}")', es_salida=True),
        escribir("¿Qué imprime?", "007", ":03d rellena con ceros hasta tener 3 cifras.",
                 codigo='print(f"{7:03d}")', es_salida=True),
        escribir("Razona: ¿qué imprime?", "1 6 40",
                 "4000 segundos tienen 1 hora (3600) y sobran 400. 400 segundos son 6 minutos y 40 segundos.",
                 codigo="h, resto = divmod(4000, 3600)\nm, s = divmod(resto, 60)\nprint(h, m, s)",
                 razon=True, es_salida=True),
        programa("Reloj de partido: pide una cantidad de segundos y muéstrala como mm:ss (siempre con 2 "
                 "cifras cada parte).\n\nEjemplo: 125 → debe aparecer: 02:05",
                 [("125", "02:05"), ("59", "00:59"), ("600", "10:00")],
                 's = int(input())\nm, s = divmod(s, 60)\nprint(f"{m:02d}:{s:02d}")', requiere=[":02d|zfill"],
                 pista='divmod(s, 60) y f"{m:02d}:{s:02d}"'),
    ], minutos=3),

    leccion("e9l3", "datetime: fechas", [
        info("Crear fechas",
             "Del módulo datetime se importa date. date(año, mes, día) crea una fecha y puedes pedirle "
             ".year, .month y .day. date.today() es la fecha de hoy.",
             c('''
             from datetime import date
             d = date(2026, 10, 13)
             print(d)
             print(d.year, d.month, d.day)
             print(date.today())
             ''')),
        info("¿Qué día de la semana?",
             ".weekday() da un número: 0 = lunes, 1 = martes, ..., 6 = domingo. Con una lista de nombres "
             "lo conviertes a palabras.",
             c('''
             from datetime import date
             dias = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]
             d = date(2026, 12, 25)
             print(d.weekday())
             print(dias[d.weekday()])
             ''')),
        escribir("Razona: ¿qué imprime?", "2 32",
                 ".month y .day son números normales: sumarles 1 no cambia de mes, aunque el 32 de febrero no exista.",
                 codigo="from datetime import date\nd = date(2026, 1, 31)\nprint(d.month + 1, d.day + 1)",
                 razon=True, es_salida=True),
        escribir("¿Qué imprime?", "1", "El 13 de octubre de 2026 es martes, y martes es el 1 (lunes es 0).",
                 codigo="from datetime import date\nprint(date(2026, 10, 13).weekday())", es_salida=True),
        opcion("date(2026, 10, 13).weekday() da 1 (martes). ¿Qué da date(2026, 10, 20).weekday()?",
               ["1", "8", "0", "2"], 0,
               "7 días después vuelve a ser martes: 1. weekday() siempre va de 0 a 6.", razon=True),
        programa("Pide un año, un mes y un día (en ese orden, un input cada uno) y muestra en qué día de la "
                 "semana cae esa fecha, en minúsculas.\n\nEjemplo: 2026, 10 y 13 → debe aparecer: martes",
                 [("2026\n10\n13", "martes"), ("2000\n1\n1", "sábado"), ("2026\n12\n25", "viernes")],
                 'from datetime import date\ndias = ' + DIAS_ES + '\n'
                 'a = int(input())\nm = int(input())\nd = int(input())\nprint(dias[date(a, m, d).weekday()])',
                 inicial="from datetime import date\ndias = " + DIAS_ES + "\n", requiere=["weekday"]),
    ]),

    leccion("e9l4", "Sumar y restar fechas", [
        info("Días entre dos fechas",
             "Si restas dos fechas obtienes un timedelta (una duración). Su .days dice cuántos días hay.",
             c('''
             from datetime import date
             navidad = date(2026, 12, 25)
             hoy = date(2026, 10, 13)
             print((navidad - hoy).days, "días para Navidad")
             ''')),
        info("Avanzar en el calendario",
             "fecha + timedelta(days=n) da la fecha n días después. date.fromisoformat(\"2026-10-13\") "
             "convierte un texto AAAA-MM-DD en fecha.",
             c('''
             from datetime import date, timedelta
             inicio = date.fromisoformat("2026-01-30")
             print(inicio + timedelta(days=3))
             ''')),
        escribir("¿Qué imprime?", "24", "Del 1 al 25 de diciembre hay 24 días.",
                 codigo="from datetime import date\nprint((date(2026, 12, 25) - date(2026, 12, 1)).days)",
                 es_salida=True),
        escribir("¿Qué imprime?", "2026-02-02", "Enero tiene 31 días: 30, 31 de enero, 1 y 2 de febrero.",
                 codigo="from datetime import date, timedelta\nprint(date(2026, 1, 30) + timedelta(days=3))",
                 es_salida=True),
        escribir("Razona: ¿qué imprime?", "365", "2026 no es bisiesto: tiene 365 días.",
                 codigo="from datetime import date\nprint((date(2027, 1, 1) - date(2026, 1, 1)).days)",
                 razon=True, es_salida=True),
        programa("Pide dos fechas en formato AAAA-MM-DD (primero la de hoy, después la del evento) y muestra "
                 "cuántos días faltan así:\n\nFaltan 73 días\n\n(para 2026-10-13 y 2026-12-25). "
                 "Si las dos fechas son iguales muestra: ¡Es hoy!\nUsa date.fromisoformat.",
                 [("2026-10-13\n2026-12-25", "Faltan 73 días"), ("2026-10-13\n2026-10-13", "¡Es hoy!"),
                  ("2026-01-05\n2026-03-01", "Faltan 55 días")],
                 c('''
                 from datetime import date
                 hoy = date.fromisoformat(input())
                 evento = date.fromisoformat(input())
                 dias = (evento - hoy).days
                 if dias == 0:
                     print("¡Es hoy!")
                 else:
                     print(f"Faltan {dias} días")
                 '''), inicial="from datetime import date\n", requiere=["fromisoformat"]),
    ]),

    leccion("e9l5", "Formato de fechas y horas", [
        info("strftime: la fecha como quieras",
             ".strftime(formato) muestra la fecha con un formato: %d día, %m mes, %Y año (4 cifras).",
             c('''
             from datetime import date
             d = date(2026, 3, 7)
             print(d.strftime("%d/%m/%Y"))
             print(d.strftime("%Y-%m-%d"))
             ''')),
        info("Fecha y hora juntas",
             "datetime (con la misma palabra que el módulo) guarda fecha Y hora. %H es la hora y %M los minutos.",
             c('''
             from datetime import datetime
             recreo = datetime(2026, 10, 13, 10, 5)
             print(recreo.strftime("%H:%M"))
             print(datetime.now().strftime("%H:%M"))
             ''')),
        escribir("¿Qué imprime?", "07/03/2026", "%d y %m siempre usan 2 cifras.",
                 codigo='from datetime import date\nprint(date(2026, 3, 7).strftime("%d/%m/%Y"))', es_salida=True),
        escribir("¿Qué imprime?", "09:05", "%H y %M también rellenan con cero.",
                 codigo='from datetime import datetime\nprint(datetime(2026, 1, 1, 9, 5).strftime("%H:%M"))',
                 es_salida=True),
        escribir("¿Qué imprime?", "01/05",
                 "El formato pone primero el mes (%m → 01) y después el día (%d → 05).",
                 codigo='from datetime import date\nprint(date(2026, 1, 5).strftime("%m/%d"))', es_salida=True),
        programa("Pide una fecha AAAA-MM-DD y muéstrala bonita, con el nombre del mes en minúsculas:\n\n"
                 "13 de octubre de 2026\n\n(para 2026-10-13). Ya tienes la lista meses.",
                 [("2026-10-13", "13 de octubre de 2026"), ("2027-01-05", "5 de enero de 2027")],
                 'from datetime import date\nmeses = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio",\n'
                 '         "agosto", "septiembre", "octubre", "noviembre", "diciembre"]\n'
                 'd = date.fromisoformat(input())\nprint(f"{d.day} de {meses[d.month - 1]} de {d.year}")',
                 inicial='from datetime import date\nmeses = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio",\n'
                         '         "agosto", "septiembre", "octubre", "noviembre", "diciembre"]\n',
                 pista="meses[d.month - 1] porque la lista empieza en 0 y enero es el mes 1."),
    ]),
]

EXAMEN_E9 = [
    escribir("¿Qué imprime?", "01:40", "divmod(100, 60) = 1 y 40.",
             codigo='m, s = divmod(100, 60)\nprint(f"{m:02d}:{s:02d}")', es_salida=True),
    escribir("¿Qué imprime?", "10", "Del 1 al 11 de enero hay 10 días.",
             codigo="from datetime import date\nprint((date(2026, 1, 11) - date(2026, 1, 1)).days)", es_salida=True),
    escribir("¿Qué imprime?", "2026-03-01", "2026 no es bisiesto: después del 28 de febrero viene el 1 de marzo.",
             codigo="from datetime import date, timedelta\nprint(date(2026, 2, 28) + timedelta(days=1))",
             razon=True, es_salida=True),
    opcion("El 1 de enero de 2026 fue jueves. ¿Qué imprime?", ["3", "4", "8", "0"], 0,
           "Una semana después sigue siendo jueves, y jueves es 3 (lunes 0, martes 1, miércoles 2).",
           codigo="from datetime import date\nprint(date(2026, 1, 8).weekday())", razon=True, es_salida=True),
    programa("Pide una cantidad de minutos y muéstrala como hh:mm (2 cifras cada parte).\n\n"
             "Ejemplo: 135 → 02:15",
             [("135", "02:15"), ("60", "01:00"), ("5", "00:05")],
             'h, m = divmod(int(input()), 60)\nprint(f"{h:02d}:{m:02d}")'),
    programa("Pide tu fecha de nacimiento y la fecha de hoy (las dos en formato AAAA-MM-DD, en ese orden) "
             "y muestra cuántos días has vivido así:\n\nDías vividos: 4383",
             [("2014-10-13\n2026-10-13", "Días vividos: 4383"), ("2026-01-01\n2026-01-31", "Días vividos: 30")],
             'from datetime import date\nn = date.fromisoformat(input())\nh = date.fromisoformat(input())\n'
             'print(f"Días vividos: {(h - n).days}")', requiere=["fromisoformat"]),
]

# ──────────────────────────────────────────────────────────────────────────
# SECCIÓN 10 · Archivos y JSON
# ──────────────────────────────────────────────────────────────────────────
E10 = [
    leccion("e10l1", "Escribir archivos", [
        info("Guardar texto en un archivo",
             "open(nombre, \"w\") abre un archivo para ESCRIBIR (si ya existía, lo borra y empieza de nuevo). "
             "Con with, Python lo cierra solo al terminar. f.write escribe texto; \\n salta de línea.",
             c('''
             with open("saludo.txt", "w") as f:
                 f.write("Hola\\n")
                 f.write("¿Cómo estás?\\n")
             print("¡Archivo guardado!")
             ''')),
        info("Leer y agregar",
             "open(nombre) abre para LEER y f.read() da todo el texto. "
             "El modo \"a\" (append) agrega al final sin borrar lo anterior.",
             c('''
             with open("saludo.txt", "a") as f:
                 f.write("¡Adiós!\\n")
             with open("saludo.txt") as f:
                 print(f.read())
             ''')),
        escribir("Razona: ¿qué imprime?", "tres",
                 'El segundo open agrega «dos» con "a", pero el tercero abre con "w" y borra todo antes de escribir «tres».',
                 codigo=c('''
                 with open("c.txt", "w") as f:
                     f.write("uno")
                 with open("c.txt", "a") as f:
                     f.write("dos")
                 with open("c.txt", "w") as f:
                     f.write("tres")
                 with open("c.txt") as f:
                     print(f.read())
                 '''), razon=True, es_salida=True),
        escribir("¿Qué imprime?", "solluna",
                 "write no agrega saltos de línea: sin \\n, los textos quedan pegados.",
                 codigo=c('''
                 with open("a.txt", "w") as f:
                     f.write("sol")
                     f.write("luna")
                 with open("a.txt") as f:
                     print(f.read())
                 '''), es_salida=True),
        escribir("Razona: ¿qué imprime?", "AB", "\"w\" escribe A; después \"a\" agrega B al final.",
                 codigo=c('''
                 with open("b.txt", "w") as f:
                     f.write("A")
                 with open("b.txt", "a") as f:
                     f.write("B")
                 with open("b.txt") as f:
                     print(f.read())
                 '''), razon=True, es_salida=True),
        programa("Pide 3 tareas (un input por tarea) y guárdalas en el archivo tareas.txt, una por línea. "
                 "Después abre el archivo, léelo y muestra su contenido.\n\n"
                 "Ejemplo: lavar, leer y jugar → debe aparecer:\nlavar\nleer\njugar",
                 [("lavar\nleer\njugar", "lavar\nleer\njugar"), ("a\nb\nc", "a\nb\nc")],
                 c('''
                 with open("tareas.txt", "w") as f:
                     for i in range(3):
                         f.write(input() + "\\n")
                 with open("tareas.txt") as f:
                     print(f.read())
                 '''), requiere=["open", "write"],
                 pista='Escribe cada tarea con f.write(tarea + "\\n") y después léelas con f.read().'),
    ], minutos=4),

    leccion("e10l2", "Leer línea por línea", [
        info("Recorrer un archivo",
             "Un archivo abierto se puede recorrer con for, línea por línea. Cada línea trae su \\n "
             "al final: .strip() lo quita.",
             c('''
             with open("frutas.txt", "w") as f:
                 f.write("manzana\\npera\\nuva\\n")
             with open("frutas.txt") as f:
                 for linea in f:
                     print("-", linea.strip())
             ''')),
        info("Números guardados como texto",
             "Todo lo que se lee de un archivo es TEXTO: para sumar, conviértelo con int().",
             c('''
             with open("puntos.txt", "w") as f:
                 f.write("10\\n25\\n7\\n")
             total = 0
             with open("puntos.txt") as f:
                 for linea in f:
                     total += int(linea)
             print(total)
             ''')),
        escribir("Razona: ¿qué imprime?", "4",
                 "El texto es 5, \\n, 7, \\n: los saltos de línea también son caracteres.",
                 codigo=c('''
                 with open("n.txt", "w") as f:
                     f.write("5\\n7\\n")
                 with open("n.txt") as f:
                     texto = f.read()
                 print(len(texto))
                 '''), razon=True, es_salida=True),
        escribir("Razona: ¿qué imprime?", "7", "Se suman 3 y 4 después de convertirlos a número.",
                 codigo=c('''
                 with open("m.txt", "w") as f:
                     f.write("3\\n4\\n")
                 total = 0
                 with open("m.txt") as f:
                     for linea in f:
                         total += int(linea)
                 print(total)
                 '''), razon=True, es_salida=True),
        opcion("¿Para qué sirve .strip() al leer líneas de un archivo?",
               ["Para quitar el salto de línea (\\n) y los espacios de los bordes", "Para borrar el archivo",
                "Para pasar a mayúsculas", "Para contar las líneas"], 0,
               "Sin strip, al imprimir aparecerían líneas vacías de más."),
        programa("Pide un número n y después n números (un input cada uno). Guárdalos en puntos.txt, uno por "
                 "línea. Después lee el archivo, súmalos y muestra:\n\nTotal: 42\n\n(para 3 números: 10, 25 y 7)",
                 [("3\n10\n25\n7", "Total: 42"), ("1\n5", "Total: 5")],
                 c('''
                 n = int(input())
                 with open("puntos.txt", "w") as f:
                     for i in range(n):
                         f.write(input() + "\\n")
                 total = 0
                 with open("puntos.txt") as f:
                     for linea in f:
                         total += int(linea)
                 print(f"Total: {total}")
                 '''), requiere=["open"]),
    ]),

    leccion("e10l3", "JSON: datos con estructura", [
        info("¿Qué es JSON?",
             "JSON es un formato de texto para guardar datos organizados (diccionarios y listas). "
             "Lo usan casi todos los juegos y páginas web. json.dumps convierte datos de Python en texto JSON.",
             c('''
             import json
             jugador = {"nombre": "Ana", "nivel": 3, "items": ["espada", "escudo"]}
             texto = json.dumps(jugador)
             print(texto)
             ''')),
        info("Del texto a los datos",
             "json.loads hace lo contrario: convierte texto JSON en diccionarios y listas de Python.",
             c('''
             import json
             datos = json.loads('{"x": 5, "y": 8}')
             print(datos["x"] + datos["y"])
             ''')),
        opcion("¿Qué imprime?",
               ['{"activo": true, "vidas": null}', "{'activo': True, 'vidas': None}",
                '{"activo": True, "vidas": None}', '{activo: true, vidas: null}'], 0,
               "JSON usa comillas dobles y escribe True como true y None como null.",
               codigo='import json\nprint(json.dumps({"activo": True, "vidas": None}))', es_salida=True,
               opciones_codigo=True),
        escribir("¿Qué imprime?", "6", "loads crea el diccionario y d[\"x\"] vale 5.",
                 codigo='import json\nd = json.loads(\'{"x": 5}\')\nprint(d["x"] + 1)', es_salida=True),
        escribir("Razona: ¿qué imprime?", "8",
                 "dumps da el TEXTO \"[10, 20]\", y len cuenta sus 8 caracteres: corchetes, coma y espacio incluidos.",
                 codigo="import json\ntexto = json.dumps([10, 20])\nprint(len(texto))", razon=True, es_salida=True),
        programa("Pide un nombre y una edad (en ese orden). Crea un diccionario con las claves \"nombre\" "
                 "(texto) y \"edad\" (número entero) y muéstralo con json.dumps.\n\n"
                 "Ejemplo: Ana y 12 → debe aparecer:\n{\"nombre\": \"Ana\", \"edad\": 12}",
                 [("Ana\n12", '{"nombre": "Ana", "edad": 12}'), ("Leo\n9", '{"nombre": "Leo", "edad": 9}')],
                 'import json\nnombre = input()\nedad = int(input())\nprint(json.dumps({"nombre": nombre, "edad": edad}))',
                 inicial="import json\n", requiere=["dumps"]),
    ], minutos=4),

    leccion("e10l4", "Guardar y cargar con JSON", [
        info("Guardar la partida",
             "json.dump(datos, archivo) guarda los datos en un archivo, y json.load(archivo) los carga.",
             c('''
             import json
             partida = {"jugador": "Leo", "vidas": 3, "nivel": 5}
             with open("partida.json", "w") as f:
                 json.dump(partida, f)
             with open("partida.json") as f:
                 cargada = json.load(f)
             print(cargada["nivel"])
             ''')),
        info("dump o dumps",
             "dump (sin s) trabaja con ARCHIVOS. dumps (con s, de «string») trabaja con TEXTO. "
             "Lo mismo pasa con load y loads.", None),
        escribir("¿Qué imprime?", "3", "Se guarda el diccionario y al cargarlo vidas sigue valiendo 3.",
                 codigo=c('''
                 import json
                 with open("d.json", "w") as f:
                     json.dump({"vidas": 3}, f)
                 with open("d.json") as f:
                     print(json.load(f)["vidas"])
                 '''), es_salida=True),
        opcion("f es un archivo abierto y datos un diccionario. ¿Qué línea da un error?",
               ["json.dump(datos, f)", "json.dumps(datos)", "json.loads('{\"a\": 1}')", "json.loads(f)"], 3,
               "loads espera un TEXTO. Para leer desde un archivo se usa json.load(f), sin s.",
               opciones_codigo=True, razon=True),
        escribir("¿Qué imprime?", "3",
                 'loads crea {"a": [1, 2, 3]}; ["a"] da la lista y [-1] su último elemento.',
                 codigo='import json\nprint(json.loads(\'{"a": [1, 2, 3]}\')["a"][-1])', es_salida=True),
        programa("Pide el nombre de un jugador y sus puntos (en ese orden). Guarda {\"jugador\": ..., "
                 "\"puntos\": ...} en partida.json con json.dump. Después cárgalo con json.load y muestra:\n\n"
                 "Jugador: Ana\nPuntos: 50",
                 [("Ana\n50", "Jugador: Ana\nPuntos: 50"), ("Leo\n7", "Jugador: Leo\nPuntos: 7")],
                 c('''
                 import json
                 datos = {"jugador": input(), "puntos": int(input())}
                 with open("partida.json", "w") as f:
                     json.dump(datos, f)
                 with open("partida.json") as f:
                     cargados = json.load(f)
                 print(f"Jugador: {cargados['jugador']}")
                 print(f"Puntos: {cargados['puntos']}")
                 '''), inicial="import json\n", requiere=["json.dump", "json.load"]),
    ]),

    leccion("e10l5", "Archivos que no existen", [
        info("Cuando el archivo no está",
             "Si intentas LEER un archivo que no existe, Python lanza FileNotFoundError. "
             "Lo puedes atrapar con try/except.",
             c('''
             try:
                 with open("no_existe.txt") as f:
                     print(f.read())
             except FileNotFoundError:
                 print("Ese archivo no existe")
             ''')),
        info("Preguntar antes: os.path.exists",
             "El módulo os habla con el sistema. os.path.exists(nombre) dice True si el archivo existe.",
             c('''
             import os
             with open("hola.txt", "w") as f:
                 f.write("hola")
             print(os.path.exists("hola.txt"))
             print(os.path.exists("chau_xyz.txt"))
             ''')),
        escribir("Razona: ¿qué imprime?", "ACD",
                 "open falla, así que la línea de «B» nunca se ejecuta: salta al except (C) y después sigue normal (D).",
                 codigo=c('''
                 mensaje = "A"
                 try:
                     open("nada_aqui_123.txt")
                     mensaje = mensaje + "B"
                 except FileNotFoundError:
                     mensaje = mensaje + "C"
                 print(mensaje + "D")
                 '''), razon=True, es_salida=True),
        escribir("¿Qué imprime?", "True",
                 'El archivo está vacío, pero existe: el modo "w" lo creó.',
                 codigo='import os\nwith open("vacio.txt", "w") as f:\n    f.write("")\nprint(os.path.exists("vacio.txt"))',
                 es_salida=True),
        opcion("¿Con qué modos de open se puede abrir un archivo que todavía NO existe sin que haya error?",
               ['"w" y "a"', 'Solo el modo de leer', "Con ninguno", 'Solo "a"'], 0,
               'Leer un archivo que no existe da FileNotFoundError; "w" y "a" lo crean.', razon=True),
        programa("El código inicial crea el archivo bienvenida.txt. Pide el nombre de un archivo: si existe, "
                 "muestra su contenido; si no, muestra «No encontré» y el nombre.\n\n"
                 "Ejemplo: si piden fantasma_xyz.txt → debe aparecer: No encontré fantasma_xyz.txt\n"
                 "y si piden bienvenida.txt → debe aparecer su contenido: ¡Hola!",
                 [("fantasma_xyz.txt", "No encontré fantasma_xyz.txt"), ("bienvenida.txt", "¡Hola!")],
                 c('''
                 with open("bienvenida.txt", "w") as f:
                     f.write("¡Hola!")
                 nombre = input()
                 try:
                     with open(nombre) as f:
                         print(f.read())
                 except FileNotFoundError:
                     print(f"No encontré {nombre}")
                 '''),
                 inicial='with open("bienvenida.txt", "w") as f:\n    f.write("¡Hola!")\n',
                 requiere=["try|exists"]),
    ], minutos=3),
]

EXAMEN_E10 = [
    escribir("¿Qué imprime?", "hola mundo", "\"w\" escribe hola, \"a\" agrega « mundo».",
             codigo=c('''
             with open("t.txt", "w") as f:
                 f.write("hola")
             with open("t.txt", "a") as f:
                 f.write(" mundo")
             with open("t.txt") as f:
                 print(f.read())
             '''), es_salida=True),
    escribir("¿Qué imprime?", "Ana", "loads crea una lista y [0] es su primer elemento.",
             codigo='import json\nprint(json.loads(\'["Ana", "Leo"]\')[0])', es_salida=True),
    escribir("Razona: ¿qué imprime?", "c",
             'Cada vuelta abre con "w", que borra lo anterior: solo queda la última palabra.',
             codigo=c('''
             for palabra in ["a", "b", "c"]:
                 with open("r.txt", "w") as f:
                     f.write(palabra)
             with open("r.txt") as f:
                 print(f.read())
             '''), razon=True, es_salida=True),
    escribir("Razona: ¿qué imprime?", "3", "Se escriben 3 líneas, así que el for da 3 vueltas.",
             codigo=c('''
             with open("l.txt", "w") as f:
                 f.write("a\\nb\\nc\\n")
             c = 0
             with open("l.txt") as f:
                 for linea in f:
                     c += 1
             print(c)
             '''), razon=True, es_salida=True),
    programa("Pide una lista de compras en formato JSON, en una sola línea (por ejemplo: "
             "{\"pan\": 2, \"leche\": 3}), conviértela con json.loads y muestra el total (la suma de los precios):"
             "\n\nTotal: 5",
             [('{"pan": 2, "leche": 3}', "Total: 5"), ('{"queso": 10}', "Total: 10")],
             'import json\ncompras = json.loads(input())\nprint(f"Total: {sum(compras.values())}")',
             requiere=["loads"]),
    programa("Pide 2 palabras (un input cada una), guárdalas en palabras.txt (una por línea), "
             "después lee el archivo y muestra las palabras en MAYÚSCULAS, una por línea.\n\n"
             "Ejemplo: sol y mar → debe aparecer:\nSOL\nMAR",
             [("sol\nmar", "SOL\nMAR"), ("hola\npy", "HOLA\nPY")],
             c('''
             with open("palabras.txt", "w") as f:
                 f.write(input() + "\\n")
                 f.write(input() + "\\n")
             with open("palabras.txt") as f:
                 for linea in f:
                     print(linea.strip().upper())
             '''), requiere=["open"]),
]

# Retos relámpago de las secciones nuevas
_MATH = "import math\n"
RELAMPAGO_E8 = [
    rapida(QI, "3.0", "print(math.sqrt(9))", 15, _MATH),
    rapida(QI, "5", "print(math.ceil(4.2))", 12, _MATH),
    rapida(QI, "4", "print(math.floor(4.8))", 12, _MATH),
    rapida(QI, "6", "print(math.factorial(3))", 15, _MATH),
    rapida(QI, "3", "print(round(math.pi))", 15, _MATH),
    rapida(QI, "5", "print(math.gcd(10, 15))", 20, _MATH),
    rapida(QI, "-1", "print(math.ceil(-1.5))", 20, _MATH),
    rapida(QI, "3.1", "from math import pi\nprint(round(pi, 1))", 15),
    rapida("¿Cuántos valores distintos puede dar random.randint(0, 5)?", ["6", "seis"], segundos=15),
    rapida(QI, "6", "import random\nprint(sum(random.sample([1, 2, 3], 3)))", 20),
]
RELAMPAGO_E9 = [
    rapida(QI, "05", 'print(f"{5:02d}")', 12),
    rapida(QI, ["(3, 1)", "(3,1)"], "print(divmod(10, 3))", 15),
    rapida(QI, "30", "from datetime import date\nprint(date(2026, 5, 31).day - date(2026, 5, 1).day)", 15),
    rapida(QI, "10", "from datetime import date\nprint((date(2026, 1, 11) - date(2026, 1, 1)).days)", 20),
    rapida(QI, "2027", "from datetime import date, timedelta\nprint((date(2026, 12, 31) + timedelta(days=1)).year)", 20),
    rapida(QI, "2026-03-01", "from datetime import date, timedelta\nprint(date(2026, 2, 28) + timedelta(days=1))", 25),
    rapida("Hoy weekday() da 5 (sábado). ¿Qué número da pasado mañana?", ["0", "cero"], segundos=15),
    rapida(QI, "02:30", "m, s = divmod(150, 60)\nprint(f\"{m:02d}:{s:02d}\")", 20),
    rapida(QI, "003", 'print(f"{3:03d}")', 15),
    rapida(QI, "14:00", 'from datetime import datetime\nprint(datetime(2026, 1, 1, 14, 0).strftime("%H:%M"))', 25),
]
RELAMPAGO_E10 = [
    rapida(QI, ["[true, null]", "[true,null]"], "import json\nprint(json.dumps([True, None]))", 20),
    rapida(QI, "5", 'import json\nprint(json.loads(\'{"a": 5}\')["a"])', 20),
    rapida(QI, "2", "with open(\"r2.txt\", \"w\") as f:\n    f.write(\"a\")\nwith open(\"r2.txt\", \"a\") as f:\n    f.write(\"b\")\nwith open(\"r2.txt\") as f:\n    print(len(f.read()))", 25),
    rapida(QI, "yo", "with open(\"r3.txt\", \"w\") as f:\n    f.write(\"hola\")\nwith open(\"r3.txt\", \"w\") as f:\n    f.write(\"yo\")\nwith open(\"r3.txt\") as f:\n    print(f.read())", 25),
    rapida(QI, "no", "try:\n    open(\"falta_xyz.txt\")\n    print(\"sí\")\nexcept FileNotFoundError:\n    print(\"no\")", 20),
    rapida(QI, "6", "import json\nprint(json.loads(\"[1, 2]\")[1] * 3)", 20),
    rapida(QI, "4", "import json\nprint(len(json.dumps(\"ab\")))", 25),
    rapida(QI, "3", 'import json\nprint(len(json.loads("[7, 8, 9]")))', 15),
    rapida(QI, "2", "print(len(\"  ok  \".strip()))", 15),
    rapida(QI, "hola", "with open(\"r4.txt\", \"w\") as f:\n    f.write(\"ho\")\n    f.write(\"la\")\nwith open(\"r4.txt\") as f:\n    print(f.read())", 20),
]

_DADOS_1 = c('''
import random
random.seed(int(input()))
d1 = random.randint(1, 6)
d2 = random.randint(1, 6)
suma = d1 + d2
print(f"Dados: {d1} y {d2}")
print(f"Suma: {suma}")
''')
_DADOS_2 = _DADOS_1 + "\n" + c('''
if suma == 7 or suma == 11:
    print("¡Ganaste!")
elif suma == 2 or suma == 3 or suma == 12:
    print("Perdiste")
else:
    print("Tira otra vez")
''')
_DADOS_3 = _DADOS_2 + "\n" + c('''
n = int(input())
ganadas = 0
for i in range(n):
    a = random.randint(1, 6)
    b = random.randint(1, 6)
    if a + b == 7 or a + b == 11:
        ganadas += 1
print(f"Ganadas: {ganadas} de {n}")
print(f"Porcentaje: {math.floor(ganadas * 100 / n)} %")
''')
_DADOS_3 = "import math\n" + _DADOS_3

PROYECTO_E8 = proyecto(
    "La feria de los dados",
    "¡Tu curso organiza un juego de dados en la feria escolar! Vas a programar la mesa de juego: "
    "tirar los dados, decidir si el jugador gana y simular muchas partidas para saber si el juego es justo. "
    "Para que la app pueda comprobar tu programa, el azar empieza con una semilla (random.seed).",
    [
        hito("Tirar dos dados",
             "Pide una semilla y úsala con random.seed. Tira dos dados con random.randint(1, 6) (primero el "
             "dado 1, después el dado 2) y muestra:\n\nDados: 2 y 5\nSuma: 7\n\n(con la semilla 1)",
             [("1", "Dados: 2 y 5\nSuma: 7"), ("2", "Dados: 1 y 1\nSuma: 2"), ("4", "Dados: 2 y 3\nSuma: 5")],
             _DADOS_1, inicial="import random\n", requiere=["seed", "randint"],
             pista="random.seed(int(input())) y luego dos random.randint(1, 6)."),
        hito("¿Ganaste?",
             "Agrega el resultado de la tirada:\n• suma 7 u 11 → ¡Ganaste!\n• suma 2, 3 o 12 → Perdiste\n"
             "• cualquier otra → Tira otra vez\n\nEjemplo (semilla 1):\nDados: 2 y 5\nSuma: 7\n¡Ganaste!",
             [("1", "Dados: 2 y 5\nSuma: 7\n¡Ganaste!"), ("2", "Dados: 1 y 1\nSuma: 2\nPerdiste"),
              ("4", "Dados: 2 y 3\nSuma: 5\nTira otra vez"), ("20", "Dados: 6 y 6\nSuma: 12\nPerdiste")],
             _DADOS_2, requiere=["elif"]),
        hito("¿Es justo el juego?",
             "Después de la primera tirada, pide un número n (segundo input) y simula n partidas más: en cada "
             "una tira el dado 1 y después el dado 2. Cuenta cuántas se ganan (suma 7 u 11) y muestra al "
             "final cuántas ganó y el porcentaje (ganadas × 100 / n redondeado hacia ABAJO con math.floor).\n\n"
             "Ejemplo con semilla 1 y n = 100:\nDados: 2 y 5\nSuma: 7\n¡Ganaste!\nGanadas: 22 de 100\nPorcentaje: 22 %",
             [("1\n100", "Dados: 2 y 5\nSuma: 7\n¡Ganaste!\nGanadas: 22 de 100\nPorcentaje: 22 %"),
              ("3\n50", "Dados: 2 y 5\nSuma: 7\n¡Ganaste!\nGanadas: 8 de 50\nPorcentaje: 16 %")],
             _DADOS_3, requiere=["floor", "for|while"],
             pista="Un for de n vueltas con dos randint dentro y un contador. math.floor(ganadas * 100 / n)."),
    ])

_EVENTO_1 = c('''
from datetime import date
hoy = date.fromisoformat(input())
evento = date.fromisoformat(input())
dias = (evento - hoy).days
if dias == 0:
    print("¡Es hoy!")
elif dias < 0:
    print("Ya pasó")
else:
    print(f"Faltan {dias} días")
''')
_EVENTO_2 = _EVENTO_1.replace("from datetime import date\n",
                              "from datetime import date\ndias_semana = " + DIAS_ES + "\n") + \
    '\nprint(f"Será un {dias_semana[evento.weekday()]}")'
_EVENTO_3 = _EVENTO_2.replace("from datetime import date\n", "from datetime import date, timedelta\n") + "\n" + c('''
semanas, resto = divmod(dias, 7)
print(f"Son {semanas} semanas y {resto} días")
aviso = evento - timedelta(days=7)
print(f"Recordatorio: {aviso.strftime('%d/%m/%Y')}")
''')

PROYECTO_E9 = proyecto(
    "El organizador de eventos",
    "El colegio quiere una app que avise cuánto falta para cada evento: la feria de ciencias, las "
    "vacaciones, un cumpleaños... Tu programa recibirá la fecha de hoy y la del evento en formato "
    "AAAA-MM-DD y dará toda la información útil.",
    [
        hito("¿Cuánto falta?",
             "Pide la fecha de hoy y después la del evento (formato AAAA-MM-DD). Muestra:\n"
             "• si faltan días → Faltan 73 días\n• si es el mismo día → ¡Es hoy!\n• si ya pasó → Ya pasó",
             [("2026-10-13\n2026-12-25", "Faltan 73 días"), ("2026-10-13\n2026-10-13", "¡Es hoy!"),
              ("2026-10-13\n2026-10-01", "Ya pasó")],
             _EVENTO_1, inicial="from datetime import date\n", requiere=["fromisoformat"],
             pista="(evento - hoy).days da los días; revisa si es 0, negativo o positivo."),
        hito("¿Qué día de la semana?",
             "Agrega en otra línea el día de la semana del evento, en minúsculas:\n\n"
             "Faltan 73 días\nSerá un viernes\n\n(2026-12-25 es viernes)",
             [("2026-10-13\n2026-12-25", "Faltan 73 días\nSerá un viernes"),
              ("2026-10-13\n2027-07-04", "Faltan 264 días\nSerá un domingo")],
             _EVENTO_2, pista="Crea la lista de días (lunes es el 0) y usa evento.weekday()."),
        hito("Semanas y recordatorio",
             "Agrega dos líneas más: cuántas semanas y días faltan (usa divmod con 7) y la fecha de un "
             "recordatorio 7 días antes del evento, con formato dd/mm/aaaa (siempre faltarán 7 días o más):\n\n"
             "Faltan 73 días\nSerá un viernes\nSon 10 semanas y 3 días\nRecordatorio: 18/12/2026",
             [("2026-10-13\n2026-12-25",
               "Faltan 73 días\nSerá un viernes\nSon 10 semanas y 3 días\nRecordatorio: 18/12/2026"),
              ("2026-10-13\n2027-07-04",
               "Faltan 264 días\nSerá un domingo\nSon 37 semanas y 5 días\nRecordatorio: 27/06/2027")],
             _EVENTO_3, requiere=["timedelta", "strftime"],
             pista="evento - timedelta(days=7) y .strftime('%d/%m/%Y')."),
    ])

_RANKING_1 = c('''
import json
n = int(input())
ranking = {}
for i in range(n):
    nombre, puntos = input().split()
    ranking[nombre] = int(puntos)
with open("ranking.json", "w") as f:
    json.dump(ranking, f)
with open("ranking.json") as f:
    cargado = json.load(f)
print(f"Jugadores guardados: {len(cargado)}")
''')
_RANKING_2 = _RANKING_1 + "\n" + c('''
mejor = ""
for nombre, puntos in cargado.items():
    if mejor == "" or puntos > cargado[mejor]:
        mejor = nombre
print(f"Primer lugar: {mejor} ({cargado[mejor]} puntos)")
''')
_RANKING_3 = _RANKING_2 + "\n" + c('''
pos = 1
for nombre in sorted(cargado, key=cargado.get, reverse=True):
    print(f"{pos}. {nombre} - {cargado[nombre]}")
    pos += 1
''')

PROYECTO_E10 = proyecto(
    "El ranking del videojuego",
    "Tu clase creó un videojuego y quiere guardar el ranking de puntajes para que no se pierda al "
    "cerrar el programa. Vas a guardar los puntajes en un archivo JSON, cargarlos y mostrar el podio.",
    [
        hito("Guardar el ranking",
             "Pide un número n y luego n líneas con el formato «nombre puntos» (por ejemplo: Ana 50). "
             "Guarda todo en un diccionario nombre → puntos (número) dentro de ranking.json con json.dump. "
             "Después cárgalo con json.load y muestra cuántos jugadores tiene:\n\nJugadores guardados: 3",
             [("3\nAna 50\nLeo 80\nMia 65", "Jugadores guardados: 3"), ("1\nTeo 10", "Jugadores guardados: 1")],
             _RANKING_1, inicial="import json\n", requiere=["json.dump", "json.load"],
             pista="nombre, puntos = input().split() y ranking[nombre] = int(puntos)."),
        hito("El primer lugar",
             "Usando lo que CARGASTE del archivo, muestra también quién tiene más puntos (no habrá empates):\n\n"
             "Jugadores guardados: 3\nPrimer lugar: Leo (80 puntos)",
             [("3\nAna 50\nLeo 80\nMia 65", "Jugadores guardados: 3\nPrimer lugar: Leo (80 puntos)"),
              ("1\nTeo 10", "Jugadores guardados: 1\nPrimer lugar: Teo (10 puntos)")],
             _RANKING_2, pista="Recorre cargado.items() y guarda el nombre con más puntos."),
        hito("El podio completo",
             "Muestra al final el ranking completo de mayor a menor puntaje, numerado:\n\n"
             "Jugadores guardados: 3\nPrimer lugar: Leo (80 puntos)\n1. Leo - 80\n2. Mia - 65\n3. Ana - 50",
             [("3\nAna 50\nLeo 80\nMia 65",
               "Jugadores guardados: 3\nPrimer lugar: Leo (80 puntos)\n1. Leo - 80\n2. Mia - 65\n3. Ana - 50"),
              ("2\nSol 5\nMax 9", "Jugadores guardados: 2\nPrimer lugar: Max (9 puntos)\n1. Max - 9\n2. Sol - 5")],
             _RANKING_3,
             pista="sorted(cargado, key=cargado.get, reverse=True) da los nombres de mayor a menor puntaje."),
    ])

DESAFIOS += [
    # ── Sección 8: math y random ────────────────────────────────────────
    desafio("d22", 8, "Números de la suerte",
            "Pide una semilla, úsala con random.seed y elige 6 números DISTINTOS del 1 al 49 con "
            "random.sample(range(1, 50), 6). Muéstralos ordenados de menor a mayor (como lista).\n\n"
            "Ejemplo (semilla 1): [5, 8, 9, 17, 32, 37]",
            [("1", "[5, 8, 9, 17, 32, 37]"), ("5", "[17, 23, 34, 40, 42, 45]")],
            "import random\nrandom.seed(int(input()))\nprint(sorted(random.sample(range(1, 50), 6)))",
            inicial="import random\n", requiere=["sample"], pista="sorted(random.sample(range(1, 50), 6))"),
    desafio("d23", 8, "¿Cuadrado perfecto?",
            "Un número es cuadrado perfecto si es el resultado de multiplicar un entero por sí mismo "
            "(16 = 4 × 4). Pide un número y muestra «Es cuadrado perfecto» o «No es cuadrado perfecto».\n"
            "Ayuda: math.isqrt(n) da la raíz entera (la parte entera de la raíz).",
            [("16", "Es cuadrado perfecto"), ("15", "No es cuadrado perfecto"), ("1", "Es cuadrado perfecto"),
             ("50", "No es cuadrado perfecto")],
            'import math\nn = int(input())\nr = math.isqrt(n)\nif r * r == n:\n    print("Es cuadrado perfecto")\n'
            'else:\n    print("No es cuadrado perfecto")',
            inicial="import math\n", pista="Si math.isqrt(n) * math.isqrt(n) == n, es cuadrado perfecto."),
    desafio("d24", 8, "Tres formas de redondear",
            "Pide un número con decimales y muestra en tres líneas: hacia abajo (math.floor), hacia arriba "
            "(math.ceil) y al más cercano (round):\n\nAbajo: 2\nArriba: 3\nCercano: 3\n\n(para 2.6)",
            [("2.6", "Abajo: 2\nArriba: 3\nCercano: 3"), ("7.2", "Abajo: 7\nArriba: 8\nCercano: 7"),
             ("-1.3", "Abajo: -2\nArriba: -1\nCercano: -1")],
            'import math\nx = float(input())\nprint(f"Abajo: {math.floor(x)}")\nprint(f"Arriba: {math.ceil(x)}")\n'
            'print(f"Cercano: {round(x)}")', inicial="import math\n",
            pista="float(input()) lee números con decimales. ¡Ojo con los negativos: floor siempre baja!"),

    # ── Sección 9: time y datetime ──────────────────────────────────────
    desafio("d25", 9, "Cazador de viernes 13",
            "Pide un año y muestra cuántos viernes 13 tiene (revisa el día 13 de cada uno de los 12 meses).\n\n"
            "Ejemplo: 2026 → Viernes 13: 3",
            [("2026", "Viernes 13: 3"), ("2027", "Viernes 13: 1")],
            'from datetime import date\nanio = int(input())\nc = 0\nfor m in range(1, 13):\n'
            '    if date(anio, m, 13).weekday() == 4:\n        c += 1\nprint(f"Viernes 13: {c}")',
            inicial="from datetime import date\n", pista="viernes es weekday() == 4."),
    desafio("d26", 9, "Vueltas cronometradas",
            "Pide los tiempos de varias vueltas en segundos, en UNA línea separados por espacios. Muestra cada "
            "vuelta como mm:ss (una por línea) y al final el total también como mm:ss:\n\n"
            "Vuelta 1: 01:05\nVuelta 2: 00:58\nTotal: 02:03\n\n(para 65 58)",
            [("65 58", "Vuelta 1: 01:05\nVuelta 2: 00:58\nTotal: 02:03"),
             ("600 30 5", "Vuelta 1: 10:00\nVuelta 2: 00:30\nVuelta 3: 00:05\nTotal: 10:35")],
            c('''
            tiempos = input().split()
            total = 0
            for i in range(len(tiempos)):
                s = int(tiempos[i])
                total += s
                m, r = divmod(s, 60)
                print(f"Vuelta {i + 1}: {m:02d}:{r:02d}")
            m, r = divmod(total, 60)
            print(f"Total: {m:02d}:{r:02d}")
            '''), pista='divmod(s, 60) y f"{m:02d}:{r:02d}" para cada tiempo.'),
    desafio("d27", 9, "Mi edad exacta",
            "Pide tu fecha de nacimiento y la fecha de hoy (AAAA-MM-DD, en ese orden) y muestra cuántos años "
            "CUMPLIDOS tienes (si este año todavía no fue tu cumpleaños, tienes uno menos):\n\nEdad: 12",
            [("2014-03-10\n2026-10-13", "Edad: 12"), ("2014-11-20\n2026-10-13", "Edad: 11"),
             ("2014-10-13\n2026-10-13", "Edad: 12")],
            c('''
            from datetime import date
            nac = date.fromisoformat(input())
            hoy = date.fromisoformat(input())
            edad = hoy.year - nac.year
            if (hoy.month, hoy.day) < (nac.month, nac.day):
                edad -= 1
            print(f"Edad: {edad}")
            '''), inicial="from datetime import date\n",
            pista="Resta los años y, si el cumpleaños de este año todavía no llegó, réstale 1."),

    # ── Sección 10: archivos y JSON ─────────────────────────────────────
    desafio("d28", 10, "Analizando un cuento",
            "El código inicial guarda un cuento en cuento.txt. Ábrelo, léelo y muestra cuántas líneas y "
            "cuántas palabras tiene:\n\nLíneas: 3\nPalabras: 13",
            [("", "Líneas: 3\nPalabras: 13")],
            'with open("cuento.txt", "w") as f:\n    f.write("Había una vez un gato\\nque quería volar\\n'
            'y lo logró en sueños\\n")\nlineas = 0\npalabras = 0\nwith open("cuento.txt") as f:\n'
            '    for linea in f:\n        lineas += 1\n        palabras += len(linea.split())\n'
            'print(f"Líneas: {lineas}")\nprint(f"Palabras: {palabras}")',
            inicial='with open("cuento.txt", "w") as f:\n    f.write("Había una vez un gato\\nque quería volar\\n'
                    'y lo logró en sueños\\n")\n',
            pista="Recorre el archivo con for: cuenta las líneas y suma len(linea.split())."),
    desafio("d29", 10, "La cuenta del supermercado",
            "Pide una lista de compras en JSON (en una línea), donde cada producto tiene precio y cantidad, "
            "por ejemplo: {\"pan\": [2, 3], \"leche\": [5, 1]}. Muestra el total a pagar (precio × cantidad "
            "de cada producto, sumado):\n\nTotal: 11",
            [('{"pan": [2, 3], "leche": [5, 1]}', "Total: 11"), ('{"jugo": [4, 2]}', "Total: 8")],
            'import json\ncompras = json.loads(input())\ntotal = 0\nfor precio, cantidad in compras.values():\n'
            '    total += precio * cantidad\nprint(f"Total: {total}")', inicial="import json\n",
            pista="json.loads(input()) da un diccionario; cada valor es una lista [precio, cantidad]."),
    desafio("d30", 10, "La agenda de contactos",
            "Pide un número n y n líneas «nombre teléfono». Guárdalas en agenda.json (diccionario nombre → "
            "teléfono) con json.dump. Después pide un nombre, CARGA la agenda con json.load y muestra su "
            "teléfono (solo el número); si no está, muestra «No está en la agenda».\n\n"
            "Ejemplo: 2 / Ana 555123 / Leo 555987 y después Leo → debe aparecer: 555987",
            [("2\nAna 555123\nLeo 555987\nLeo", "555987"), ("1\nMia 111\nTeo", "No está en la agenda")],
            c('''
            import json
            n = int(input())
            agenda = {}
            for i in range(n):
                nombre, tel = input().split()
                agenda[nombre] = tel
            with open("agenda.json", "w") as f:
                json.dump(agenda, f)
            buscado = input()
            with open("agenda.json") as f:
                cargada = json.load(f)
            if buscado in cargada:
                print(cargada[buscado])
            else:
                print("No está en la agenda")
            '''), inicial="import json\n", requiere=["json.dump", "json.load"]),
]

# ══════════════════════════════════════════════════════════════════════════
# ETAPA 3 · Python avanzado: objetos y algoritmos (temas del PCAP™)
# ══════════════════════════════════════════════════════════════════════════

# ──────────────────────────────────────────────────────────────────────────
# SECCIÓN 11 · Tuplas, conjuntos y comprensiones
# ──────────────────────────────────────────────────────────────────────────
E11 = [
    leccion("e11l1", "Tuplas: listas que no cambian", [
        info("¿Qué es una tupla?",
             "Una tupla es como una lista, pero va entre paréntesis y NO se puede cambiar después de "
             "crearla. Sirve para datos que van juntos, como las coordenadas de un punto.",
             c('''
             punto = (3, 7)
             print(punto[0])
             print(len(punto))
             ''')),
        info("Desempaquetar e intercambiar",
             "Puedes sacar los valores de una tupla en varias variables a la vez; así "
             "se intercambian dos variables en una línea.",
             c('''
             x, y = (3, 7)
             print(x, y)
             a, b = 1, 2
             a, b = b, a
             print(a, b)
             ''')),
        escribir("¿Qué imprime?", "5", "El índice 1 es el segundo elemento.",
                 codigo="t = (4, 5, 6)\nprint(t[1])", es_salida=True),
        opcion("¿Qué imprime?", ["(9, 2, 3)", "Da un error TypeError", "(1, 2, 3)", "(9, 1, 2)"], 0,
               "La tupla no se cambió: se creó una tupla NUEVA y se guardó en t. Eso sí está permitido.",
               codigo="t = (1, 2, 3)\nt = (9, t[1], t[2])\nprint(t)", razon=True, es_salida=True),
        escribir("Razona: ¿qué imprime?", "5", "Después del intercambio a vale 8 y b vale 3: 8 - 3 = 5.",
                 codigo="a, b = 3, 8\na, b = b, a\nprint(a - b)", razon=True, es_salida=True),
        escribir("¿Qué imprime?", "14", "x vale 2 e y vale 7.",
                 codigo="punto = (2, 7)\nx, y = punto\nprint(x * y)", es_salida=True),
        programa("Pide dos números x e y (primero x, después y), guárdalos en la tupla punto = (x, y) y "
                 "muestra el punto y su cuadrante:\n• x > 0 e y > 0 → 1 · x < 0 e y > 0 → 2\n"
                 "• x < 0 e y < 0 → 3 · x > 0 e y < 0 → 4 · si alguno es 0 → Sobre un eje\n\n"
                 "Ejemplo: 3 y 4 → debe aparecer:\nPunto: (3, 4)\nCuadrante: 1",
                 [("3\n4", "Punto: (3, 4)\nCuadrante: 1"), ("-2\n5", "Punto: (-2, 5)\nCuadrante: 2"),
                  ("-1\n-1", "Punto: (-1, -1)\nCuadrante: 3"), ("0\n7", "Punto: (0, 7)\nCuadrante: Sobre un eje")],
                 c('''
                 x = int(input())
                 y = int(input())
                 punto = (x, y)
                 print(f"Punto: {punto}")
                 if x == 0 or y == 0:
                     c = "Sobre un eje"
                 elif x > 0 and y > 0:
                     c = 1
                 elif x < 0 and y > 0:
                     c = 2
                 elif x < 0:
                     c = 3
                 else:
                     c = 4
                 print(f"Cuadrante: {c}")
                 '''), requiere=["punto"], pista="Revisa primero el caso «sobre un eje» (x o y igual a 0)."),
    ]),

    leccion("e11l2", "Conjuntos: sin repetidos", [
        info("¿Qué es un conjunto (set)?",
             "Un set guarda elementos SIN repetir y sin un orden fijo. set(lista) elimina los repetidos.",
             c('''
             numeros = {1, 2, 2, 3, 3, 3}
             print(len(numeros))
             print(sorted(set([5, 1, 5, 2])))
             ''')),
        info("Agregar y buscar",
             ".add() agrega un elemento e in pregunta si está. Buscar en un set es muy rápido, "
             "aunque tenga millones de elementos.",
             c('''
             vistos = set()
             vistos.add("gato")
             vistos.add("perro")
             vistos.add("gato")
             print(len(vistos))
             print("perro" in vistos)
             ''')),
        escribir("¿Qué imprime?", "3", "Sin repetidos quedan 1, 2 y 3.",
                 codigo="print(len({1, 2, 2, 3, 3, 3}))", es_salida=True),
        escribir("¿Qué imprime?", ["[1, 2, 5]", "[1,2,5]"], "set quita los repetidos y sorted los ordena.",
                 codigo="print(sorted(set([5, 1, 5, 2, 1])))", es_salida=True),
        escribir("Razona: ¿qué imprime?", "3", "«banana» solo usa las letras b, a y n.",
                 codigo='print(len(set("banana")))', razon=True, es_salida=True),
        escribir("Razona: ¿qué imprime?", "2",
                 "Hay 5 visitas pero solo 3 países distintos: 2 visitas fueron a países repetidos.",
                 codigo='visitas = ["Chile", "Perú", "Chile", "México", "Perú"]\nprint(len(visitas) - len(set(visitas)))',
                 razon=True, es_salida=True),
        programa("Pide una frase y muestra cuántas palabras DISTINTAS tiene, sin importar mayúsculas "
                 "(solo el número). Usa un set.\n\nEjemplo: «el sol y el mar» → 4",
                 [("el sol y el mar", "4"), ("Hola hola HOLA", "1"), ("uno dos tres", "3")],
                 "print(len(set(input().lower().split())))", requiere=["set"]),
    ], minutos=3),

    leccion("e11l3", "Operaciones con conjuntos", [
        info("Juntar, cruzar y restar",
             "a & b → lo que está en LOS DOS (intersección)\na | b → todo junto (unión)\n"
             "a - b → lo que está en a pero NO en b (diferencia)",
             c('''
             ana = {"fútbol", "ajedrez", "natación"}
             leo = {"ajedrez", "tenis"}
             print(sorted(ana & leo))
             print(sorted(ana | leo))
             print(sorted(ana - leo))
             ''')),
        info("Ordenar para mostrar",
             "Como los sets no tienen orden, usa sorted() cuando quieras mostrarlos siempre igual.", None),
        escribir("¿Qué imprime?", ["[2, 3]", "[2,3]"], "2 y 3 están en los dos conjuntos.",
                 codigo="a = {1, 2, 3}\nb = {2, 3, 4}\nprint(sorted(a & b))", es_salida=True),
        escribir("¿Qué imprime?", ["[2, 3]", "[2,3]"],
                 "La unión da {1, 2, 3, 4} y después se quitan el 1 y el 4.",
                 codigo="print(sorted(({1, 2, 3} | {3, 4}) - {1, 4}))", es_salida=True),
        escribir("Razona: ¿qué imprime?", ["[1, 3]", "[1,3]"], "Se quitan el 2 y el 4.",
                 codigo="print(sorted({1, 2, 3, 4} - {2, 4}))", razon=True, es_salida=True),
        opcion("Ana juega {fútbol, ajedrez, tenis} y Leo {tenis, natación}. Quieres los juegos que SOLO "
               "juega Ana. ¿Qué operación usas?", ["a - b", "b - a", "a & b", "a | b"], 0,
               "a - b deja lo de Ana que Leo no juega: fútbol y ajedrez. b - a sería lo que solo juega Leo.",
               razon=True),
        programa("Pide los gustos de Ana en una línea y los de Leo en otra (palabras separadas por "
                 "espacios). Muestra los gustos en común, ordenados alfabéticamente, como lista.\n\n"
                 "Ejemplo: «pizza helado sushi» y «sushi pizza tacos» → debe aparecer:\n['pizza', 'sushi']",
                 [("pizza helado sushi\nsushi pizza tacos", "['pizza', 'sushi']"), ("a b\nc d", "[]")],
                 "ana = set(input().split())\nleo = set(input().split())\nprint(sorted(ana & leo))",
                 requiere=["&|intersection"]),
    ], minutos=3),

    leccion("e11l4", "Comprensiones de listas", [
        info("Crear listas en una línea",
             "Una comprensión crea una lista nueva a partir de otra: [expresión for x in lista]. "
             "Es como un for, pero más corto.",
             c('''
             numeros = [1, 2, 3, 4]
             dobles = [x * 2 for x in numeros]
             print(dobles)
             ''')),
        info("Con filtro",
             "Agrega un if al final para quedarte solo con algunos elementos.",
             c('''
             pares = [x for x in range(10) if x % 2 == 0]
             print(pares)
             ''')),
        escribir("¿Qué imprime?", ["[3, 3, 4]", "[3,3,4]"],
                 "La comprensión guarda el largo de cada palabra: uno (3), dos (3), tres (4).",
                 codigo='print([len(p) for p in "uno dos tres".split()])', es_salida=True),
        escribir("¿Qué imprime?", ["[0, 3, 6, 9]", "[0,3,6,9]"], "Solo pasan los múltiplos de 3.",
                 codigo="print([x for x in range(10) if x % 3 == 0])", es_salida=True),
        escribir("Razona: ¿qué imprime?", "14", "Los cuadrados de 1, 2 y 3 son 1, 4 y 9: suman 14.",
                 codigo="print(sum([x * x for x in range(1, 4)]))", razon=True, es_salida=True),
        opcion("¿Qué comprensión hace lo mismo que este bucle?",
               ["r = [n + 1 for n in l]", "r = [l + 1 for n in r]", "r = (n + 1 in l)", "r = [n for n + 1 in l]"], 0,
               "[expresión for variable in lista]", codigo="r = []\nfor n in l:\n    r.append(n + 1)",
               opciones_codigo=True),
        programa("Pide números en una línea (separados por espacios). Usando UNA comprensión de lista, "
                 "crea la lista de los números PARES multiplicados por 10 y muéstrala.\n\n"
                 "Ejemplo: 1 2 3 4 → debe aparecer: [20, 40]",
                 [("1 2 3 4", "[20, 40]"), ("5 7", "[]"), ("10 11 12", "[100, 120]")],
                 "nums = input().split()\nprint([int(x) * 10 for x in nums if int(x) % 2 == 0])",
                 requiere=["[", "for"], pista="[int(x) * 10 for x in nums if int(x) % 2 == 0]"),
    ], minutos=3),

    leccion("e11l5", "Diccionarios por comprensión, zip y enumerate", [
        info("Diccionarios en una línea",
             "También hay comprensiones de diccionarios: {clave: valor for x in algo}.",
             c('''
             cuadrados = {x: x * x for x in range(1, 5)}
             print(cuadrados)
             ''')),
        info("zip y enumerate",
             "zip(a, b) recorre dos listas a la vez, en pareja. enumerate(lista) da la posición y el "
             "elemento.",
             c('''
             nombres = ["Ana", "Leo"]
             edades = [12, 11]
             for n, e in zip(nombres, edades):
                 print(n, e)
             for i, letra in enumerate("sol"):
                 print(i, letra)
             ''')),
        escribir("¿Qué imprime?", ["{1: 1, 2: 4, 3: 9}", "{1:1, 2:4, 3:9}"], "Cada número con su cuadrado.",
                 codigo="print({x: x * x for x in range(1, 4)})", es_salida=True),
        escribir("¿Qué imprime?", ["{'Ana': 12, 'Leo': 11}"], "zip forma las parejas y dict las vuelve diccionario.",
                 codigo='nombres = ["Ana", "Leo"]\nedades = [12, 11]\nprint(dict(zip(nombres, edades)))',
                 es_salida=True),
        escribir("¿Qué imprime?", "2", "enumerate da las posiciones 0, 1, 2, 3: la «l» está en la 2.",
                 codigo='for i, c in enumerate("hola"):\n    if c == "l":\n        print(i)', es_salida=True),
        escribir("Razona: ¿qué imprime?", "2", "zip se detiene cuando se acaba la lista más corta.",
                 codigo="print(len(list(zip([1, 2, 3], [4, 5]))))", razon=True, es_salida=True),
        programa("Pide palabras en una línea y muestra un diccionario palabra → cantidad de letras, "
                 "creado con UNA comprensión de diccionario.\n\nEjemplo: «sol luna» → debe aparecer:\n"
                 "{'sol': 3, 'luna': 4}",
                 [("sol luna", "{'sol': 3, 'luna': 4}"), ("a bb", "{'a': 1, 'bb': 2}")],
                 "print({p: len(p) for p in input().split()})", requiere=["{", "for"]),
    ]),
]

EXAMEN_E11 = [
    escribir("¿Qué imprime?", "53", "Tras el intercambio a = 5 y b = 3: 5 × 10 + 3 = 53.",
             codigo="a, b = 3, 5\na, b = b, a\nprint(a * 10 + b)", es_salida=True),
    escribir("¿Qué imprime?", "6", "Las letras distintas de «programa» son p, r, o, g, a y m.",
             codigo='print(len(set("programa")))', es_salida=True),
    escribir("¿Qué imprime?", ["[3]", "[3]"], "Solo el 3 está en los tres conjuntos.",
             codigo="print(sorted({1, 2, 3} & {2, 3} & {3, 4}))", razon=True, es_salida=True),
    escribir("Razona: ¿qué imprime?", ["[3, 9, 15]", "[3,9,15]"],
             "Pasan los múltiplos de 3 que además son impares: 3, 9 y 15.",
             codigo="print([x for x in range(1, 20) if x % 3 == 0 and x % 2 == 1])", razon=True, es_salida=True),
    programa("Pide dos líneas de números (separados por espacios) y muestra, ordenados, los números que "
             "están en la PRIMERA línea pero no en la segunda, como lista.\n\nEjemplo: «1 2 3 4» y «2 4» → [1, 3]",
             [("1 2 3 4\n2 4", "[1, 3]"), ("5 6\n5 6", "[]"), ("9 8 7\n1", "[7, 8, 9]")],
             "a = set(map(int, input().split()))\nb = set(map(int, input().split()))\nprint(sorted(a - b))"),
    programa("Pide una palabra y muestra un diccionario letra → cuántas veces aparece, solo para las "
             "letras que aparecen MÁS de una vez, en el orden en que aparecen por primera vez.\n\n"
             "Ejemplo: «banana» → {'a': 3, 'n': 2}",
             [("banana", "{'a': 3, 'n': 2}"), ("sol", "{}"), ("ooso", "{'o': 3}")],
             "p = input()\nprint({c: p.count(c) for c in dict.fromkeys(p) if p.count(c) > 1})",
             pista="Recorre las letras sin repetir (en orden) y usa p.count(letra)."),
]

RELAMPAGO_E11 = [
    rapida(QI, "1", "t = (5, 6)\nx, y = t\nprint(y - x)", 15),
    rapida(QI, "3", "print(len({1, 1, 2, 3}))", 12),
    rapida(QI, ["[2]"], "print(sorted({1, 2} & {2, 3}))", 15),
    rapida(QI, ["[1, 2, 3]", "[1,2,3]"], "print(sorted({1, 2} | {2, 3}))", 15),
    rapida(QI, ["[0, 1, 4, 9]", "[0,1,4,9]"], "print([x * x for x in range(4)])", 20),
    rapida(QI, "2 1", "a, b = 1, 2\na, b = b, a\nprint(a, b)", 15),
    rapida(QI, "False", "print(\"ab\" in {\"a\", \"b\"})", 15),
    rapida(QI, ["[0, 2, 4]", "[0,2,4]"], "print([x for x in range(5) if x % 2 == 0])", 20),
    rapida(QI, "2", 'print(len(set("ojo")))', 15),
    rapida(QI, "0 a", 'for i, c in enumerate("ab"):\n    print(i, c)\n    break', 20),
]

# ──────────────────────────────────────────────────────────────────────────
# SECCIÓN 12 · Funciones poderosas
# ──────────────────────────────────────────────────────────────────────────
E12 = [
    leccion("e12l1", "Valores por defecto y argumentos con nombre", [
        info("Parámetros con valor por defecto",
             "Un parámetro puede tener un valor por defecto: si no lo pasas, usa ese valor.",
             c('''
             def saludar(nombre, saludo="Hola"):
                 return f"{saludo}, {nombre}!"

             print(saludar("Ana"))
             print(saludar("Leo", "Buenos días"))
             ''')),
        info("Argumentos con nombre",
             "Al llamar una función puedes decir el nombre del parámetro: así el orden ya no importa.",
             c('''
             def saludar(nombre, saludo="Hola"):
                 return f"{saludo}, {nombre}!"

             print(saludar(saludo="Hey", nombre="Mia"))
             ''')),
        escribir("¿Qué imprime?", "2",
                 "Con nombres, el orden no importa: a = 5 y b = 3. 5 - 3 = 2.",
                 codigo="def f(a, b=10):\n    return a - b\n\nprint(f(b=3, a=5))", es_salida=True),
        escribir("Razona: ¿qué imprime?", "10",
                 "f(30) = 30 - 10 = 20, y f(20) = 20 - 10 = 10.",
                 codigo="def f(a, b=10):\n    return a - b\n\nprint(f(f(30)))", razon=True, es_salida=True),
        escribir("Razona: ¿qué imprime?", "12", "x = 1, y usa su valor por defecto 2, z = 10: 1 × 2 + 10 = 12.",
                 codigo="def g(x, y=2, z=3):\n    return x * y + z\n\nprint(g(1, z=10))", razon=True, es_salida=True),
        opcion("Con def h(a, b=1), ¿qué llamada da error?", ["h(5)", "h(5, 2)", "h()", "h(b=3, a=1)"], 2,
               "a no tiene valor por defecto: hay que pasarlo sí o sí.", opciones_codigo=True),
        programa("Crea una función precio_final(precio, descuento=0) que devuelva el precio con el "
                 "descuento aplicado (descuento en %, usa división entera: precio - precio * descuento // 100).\n"
                 "Pide el precio y el descuento (en ese orden) y muestra el precio final.\n\n"
                 "Ejemplo: 100 y 20 → 80",
                 [("100\n20", "80"), ("50\n0", "50"), ("30\n10", "27")],
                 "def precio_final(precio, descuento=0):\n    return precio - precio * descuento // 100\n\n"
                 "p = int(input())\nd = int(input())\nprint(precio_final(p, d))",
                 requiere=["def precio_final", "descuento=0|descuento = 0"]),
    ], minutos=3),

    leccion("e12l2", "Devolver varias cosas y *args", [
        info("Devolver más de un valor",
             "Una función puede devolver varios valores separados por coma (es una tupla) y los "
             "recibes desempaquetando.",
             c('''
             def menor_y_mayor(lista):
                 return min(lista), max(lista)

             a, b = menor_y_mayor([4, 9, 1])
             print(a, b)
             ''')),
        info("*args: tantos argumentos como quieras",
             "Con un asterisco, la función acepta cualquier cantidad de argumentos y los recibe como "
             "una tupla.",
             c('''
             def total(*numeros):
                 return sum(numeros)

             print(total(1, 2))
             print(total(5, 5, 5, 5))
             ''')),
        escribir("¿Qué imprime?", "8", "menor = 1 y mayor = 9: 9 - 1 = 8.",
                 codigo="def mm(l):\n    return min(l), max(l)\n\nmenor, mayor = mm([4, 9, 1])\nprint(mayor - menor)",
                 es_salida=True),
        escribir("¿Qué imprime?", "10", "*n junta los 4 números: 1 + 2 + 3 + 4.",
                 codigo="def total(*n):\n    return sum(n)\n\nprint(total(1, 2, 3, 4))", es_salida=True),
        escribir("Razona: ¿qué imprime?", "2", "cuenta() recibe 0 cosas y cuenta(\"a\", \"b\") recibe 2.",
                 codigo='def cuenta(*cosas):\n    return len(cosas)\n\nprint(cuenta() + cuenta("a", "b"))',
                 razon=True, es_salida=True),
        escribir("Razona: ¿qué imprime?", "15",
                 "primero recibe el 5 y *resto junta los otros tres: 5 × 3 = 15.",
                 codigo="def f(primero, *resto):\n    return primero * len(resto)\n\nprint(f(5, 1, 1, 1))",
                 razon=True, es_salida=True),
        programa("Crea def estadisticas(*notas) que DEVUELVA dos valores: el promedio redondeado a 1 decimal "
                 "y la nota máxima. Pide notas en una línea, llama a estadisticas(*lista) y muestra:\n\n"
                 "Promedio: 8.0\nMáxima: 9\n\n(para 7 9 8)",
                 [("7 9 8", "Promedio: 8.0\nMáxima: 9"), ("10 5", "Promedio: 7.5\nMáxima: 10")],
                 "def estadisticas(*notas):\n    return round(sum(notas) / len(notas), 1), max(notas)\n\n"
                 "lista = [int(x) for x in input().split()]\nprom, maxima = estadisticas(*lista)\n"
                 'print(f"Promedio: {prom}")\nprint(f"Máxima: {maxima}")',
                 requiere=["def estadisticas(*"]),
    ]),

    leccion("e12l3", "lambda, sorted y key", [
        info("Funciones de una línea: lambda",
             "lambda crea una función pequeña sin nombre: lambda x: x * 2 recibe x y devuelve x * 2.",
             c('''
             doble = lambda x: x * 2
             print(doble(5))
             ''')),
        info("Ordenar con un criterio",
             "sorted(lista, key=función) ordena según lo que devuelva la función. Con reverse=True, de "
             "mayor a menor. max y min también aceptan key.",
             c('''
             palabras = ["sol", "a", "luna"]
             print(sorted(palabras, key=len))
             puntos = {"Ana": 50, "Leo": 80}
             print(sorted(puntos, key=lambda n: puntos[n], reverse=True))
             ''')),
        escribir("¿Qué imprime?", "77",
                 "f(3, 4) = 30 + 4 = 34 y f(4, 3) = 40 + 3 = 43: 34 + 43 = 77.",
                 codigo="f = lambda x, y: x * 10 + y\nprint(f(3, 4) + f(4, 3))", es_salida=True),
        escribir("¿Qué imprime?", ["['a', 'sol', 'luna']"], "Ordena por cantidad de letras: 1, 3, 4.",
                 codigo='print(sorted(["sol", "a", "luna"], key=len))', es_salida=True),
        escribir("Razona: ¿qué imprime?", "banana", "max con key=len busca la palabra más LARGA.",
                 codigo='print(max(["pera", "kiwi", "banana"], key=len))', razon=True, es_salida=True),
        opcion("Razona: ¿qué imprime?", ["[10, 7, 3]", "[3, 7, 10]", "[10, 3, 7]", "[3, 10, 7]"], 0,
               "Ordena por el resto al dividir entre 5: 10 → 0, 7 → 2, 3 → 3.",
               codigo="print(sorted([3, 10, 7], key=lambda n: n % 5))", razon=True, es_salida=True),
        programa("Pide un número n y n líneas «nombre puntos». Muestra los nombres ordenados de MAYOR a "
                 "menor puntaje, separados por coma y espacio. Usa sorted con key=lambda.\n\n"
                 "Ejemplo: 3 / Ana 50 / Leo 80 / Mia 65 → Leo, Mia, Ana",
                 [("3\nAna 50\nLeo 80\nMia 65", "Leo, Mia, Ana"), ("2\nSol 5\nMax 9", "Max, Sol")],
                 c('''
                 n = int(input())
                 puntos = {}
                 for i in range(n):
                     nombre, p = input().split()
                     puntos[nombre] = int(p)
                 print(", ".join(sorted(puntos, key=lambda x: puntos[x], reverse=True)))
                 '''), requiere=["lambda"], pista='", ".join(lista) une los nombres con coma y espacio.'),
    ]),

    leccion("e12l4", "map y filter", [
        info("map: aplicar a todos",
             "map(función, lista) aplica la función a cada elemento. Se convierte en lista con list().",
             c('''
             numeros = list(map(int, "4 8 15".split()))
             print(numeros)
             print(list(map(lambda x: x + 1, numeros)))
             ''')),
        info("filter: quedarse con algunos",
             "filter(función, lista) deja solo los elementos donde la función da True.",
             c('''
             pares = list(filter(lambda x: x % 2 == 0, range(10)))
             print(pares)
             ''')),
        escribir("¿Qué imprime?", ["['los', 'ram']", "['los','ram']"],
                 "map da vuelta cada palabra con [::-1].",
                 codigo='print(list(map(lambda p: p[::-1], ["sol", "mar"])))', es_salida=True),
        escribir("¿Qué imprime?", ["[0, 2, 4, 6]", "[0,2,4,6]"], "Solo pasan los pares del 0 al 6.",
                 codigo="print(list(filter(lambda x: x % 2 == 0, range(7))))", es_salida=True),
        escribir("¿Qué imprime?", ["[1, 2, 3]", "[1,2,3]"], "map(int, ...) convierte cada texto en número.",
                 codigo='print(list(map(int, "1 2 3".split())))', es_salida=True),
        escribir("Razona: ¿qué imprime?", "5", "map(len, ...) da 2 y 3, que suman 5.",
                 codigo='print(sum(map(len, ["ab", "cde"])))', razon=True, es_salida=True),
        programa("Pide temperaturas en grados Celsius en una línea y muestra la lista en Fahrenheit, "
                 "usando map. Fórmula (con división entera): c * 9 // 5 + 32.\n\n"
                 "Ejemplo: 0 100 30 → [32, 212, 86]",
                 [("0 100 30", "[32, 212, 86]"), ("-40 37", "[-40, 98]")],
                 "cs = map(int, input().split())\nprint(list(map(lambda c: c * 9 // 5 + 32, cs)))",
                 requiere=["map"]),
    ], minutos=3),

    leccion("e12l5", "Recursión: funciones que se llaman a sí mismas", [
        info("Una función dentro de sí misma",
             "Una función recursiva se llama a sí misma con un problema más pequeño, hasta llegar a un "
             "CASO BASE que se responde directo. Así se calcula el factorial: 4! = 4 × 3!",
             c('''
             def factorial(n):
                 if n == 0:          # caso base
                     return 1
                 return n * factorial(n - 1)

             print(factorial(5))
             ''')),
        info("Sin caso base no hay final",
             "Si olvidas el caso base, la función se llama para siempre y Python se detiene con un "
             "RecursionError.", None),
        escribir("¿Qué imprime?", "24", "4 × 3 × 2 × 1 = 24.",
                 codigo="def f(n):\n    if n == 0:\n        return 1\n    return n * f(n - 1)\n\nprint(f(4))",
                 es_salida=True),
        escribir("¿Cuántas líneas imprime?", ["3", "tres"], "Imprime 3, 2 y 1; con 0 se detiene.",
                 codigo="def cuenta(n):\n    if n == 0:\n        return\n    print(n)\n    cuenta(n - 1)\n\ncuenta(3)"),
        escribir("Razona: ¿qué imprime?", "15", "5 + 4 + 3 + 2 + 1 = 15.",
                 codigo="def suma(n):\n    if n == 1:\n        return 1\n    return n + suma(n - 1)\n\nprint(suma(5))",
                 razon=True, es_salida=True),
        escribir("Razona: ¿qué imprime?", "4",
                 "f(7) = f(5) + 1 = f(3) + 2 = f(1) + 3, y f(1) es 1 (caso base): 1 + 3 = 4.",
                 codigo="def f(n):\n    if n <= 1:\n        return n\n    return f(n - 2) + 1\n\nprint(f(7))",
                 razon=True, es_salida=True),
        programa("Crea una función RECURSIVA potencia(base, exp) que calcule base elevado a exp SIN usar ** "
                 "(caso base: exp == 0 → 1). Pide base y exponente y muestra el resultado.\n\n"
                 "Ejemplo: 2 y 5 → 32",
                 [("2\n5", "32"), ("3\n0", "1"), ("5\n3", "125")],
                 "def potencia(base, exp):\n    if exp == 0:\n        return 1\n    return base * potencia(base, exp - 1)\n\n"
                 "b = int(input())\ne = int(input())\nprint(potencia(b, e))",
                 requiere=["def potencia"], pista="potencia(b, e) = b × potencia(b, e - 1)"),
    ]),
]

EXAMEN_E12 = [
    escribir("¿Qué imprime?", "12",
             "f(2) usa y = 5: 2 × 5 = 10. f(2, 1) = 2 × 1 = 2. 10 + 2 = 12.",
             codigo="def f(x, y=5):\n    return x * y\n\nprint(f(2) + f(2, 1))", es_salida=True),
    escribir("Razona: ¿qué imprime?", "-2",
             "f(9, 8, 7) = 7 - 9 = -2. f(2) recibe una sola cosa: a[-1] y a[0] son el mismo 2, así que da 0.",
             codigo="def f(*a):\n    return a[-1] - a[0]\n\nprint(f(9, 8, 7) + f(2))", razon=True, es_salida=True),
    escribir("¿Qué imprime?", ["['kiwi', 'banana']"], "Ordena por la primera letra (b va antes que k) y reverse=True lo invierte: kiwi, banana.",
             codigo='print(sorted(["banana", "kiwi"], key=lambda p: p[0], reverse=True))', razon=True, es_salida=True),
    escribir("¿Qué imprime?", "16", "2 elevado a la 4 de forma recursiva.",
             codigo="def p(n):\n    if n == 0:\n        return 1\n    return 2 * p(n - 1)\n\nprint(p(4))", es_salida=True),
    programa("Pide números en una línea y muestra la lista de los NEGATIVOS convertidos en positivos "
             "(usa filter y map).\n\nEjemplo: 3 -2 5 -7 → [2, 7]",
             [("3 -2 5 -7", "[2, 7]"), ("1 2", "[]")],
             "n = map(int, input().split())\nprint(list(map(abs, filter(lambda x: x < 0, n))))",
             requiere=["filter"]),
    programa("Crea una función RECURSIVA suma_digitos(n) que sume los dígitos de n (caso base: n < 10). "
             "Pide un número y muestra el resultado.\n\nEjemplo: 1234 → 10",
             [("1234", "10"), ("7", "7"), ("905", "14")],
             "def suma_digitos(n):\n    if n < 10:\n        return n\n    return n % 10 + suma_digitos(n // 10)\n\n"
             "print(suma_digitos(int(input())))", requiere=["def suma_digitos"]),
]

RELAMPAGO_E12 = [
    rapida(QI, "10", "def f(a, b=4):\n    return a * b\nprint(f(b=2, a=5))", 20),
    rapida(QI, "2", "def f(a, b=4):\n    return a + b\nprint(f(1, 1))", 15),
    rapida(QI, "3", "f = lambda x: x % 3\nprint(f(10) + f(11))", 20),
    rapida(QI, "6", "def f(*a):\n    return sum(a) // len(a)\nprint(f(4, 6, 8))", 20),
    rapida(QI, ["['b', 'aa']"], 'print(sorted(["aa", "b"], key=len))', 20),
    rapida(QI, ["[1, 2, 0]", "[1,2,0]"], "print(list(map(len, [\"a\", \"bb\", \"\"])))", 20),
    rapida(QI, ["[3]"], "print(list(filter(lambda x: x > 2, [1, 2, 3])))", 20),
    rapida(QI, "6", "def f(n):\n    if n == 0:\n        return 0\n    return n + f(n - 1)\nprint(f(3))", 25),
    rapida(QI, "-9", "print(max([4, -9, 2], key=abs))", 20),
    rapida(QI, "1 5", "def mm(l):\n    return min(l), max(l)\na, b = mm([5, 1])\nprint(a, b)", 20),
]

# ──────────────────────────────────────────────────────────────────────────
# SECCIÓN 13 · Clases y objetos (programación orientada a objetos I)
# ──────────────────────────────────────────────────────────────────────────
_GATO = 'class Gato:\n    def __init__(self, nombre):\n        self.nombre = nombre\n\n'

E13 = [
    leccion("e13l1", "Tu primera clase", [
        info("Clases y objetos",
             "Una CLASE es un molde (como el plano de una casa) y un OBJETO es algo hecho con ese molde. "
             "__init__ se ejecuta al crear el objeto y guarda sus datos en self (el propio objeto).",
             c('''
             class Perro:
                 def __init__(self, nombre, edad):
                     self.nombre = nombre
                     self.edad = edad

             toby = Perro("Toby", 3)
             print(toby.nombre, toby.edad)
             ''')),
        info("Métodos: lo que el objeto sabe hacer",
             "Un método es una función dentro de la clase. Su primer parámetro siempre es self.",
             c('''
             class Perro:
                 def __init__(self, nombre):
                     self.nombre = nombre

                 def ladrar(self):
                     print(f"{self.nombre} dice: ¡Guau!")

             Perro("Toby").ladrar()
             Perro("Rex").ladrar()
             ''')),
        escribir("¿Qué imprime?", "Misu 14",
                 "__init__ guarda la edad ya multiplicada: 2 × 7 = 14.",
                 codigo=c('''
                 class Gato:
                     def __init__(self, nombre, edad):
                         self.nombre = nombre
                         self.edad = edad * 7
                 g = Gato("Misu", 2)
                 print(g.nombre, g.edad)
                 '''), es_salida=True),
        opcion("¿Qué le falta a este código para funcionar?",
               ["El parámetro self en ladrar", "Un método __init__", "Comillas simples", "Nada, funciona"], 0,
               "Todo método recibe el objeto como primer parámetro. Sin self, Python da un TypeError al llamarlo.",
               codigo='class Perro:\n    def ladrar():\n        return "Guau"\n\nprint(Perro().ladrar())', razon=True),
        escribir("¿Qué imprime?", "AB", "Cada objeto guarda su propio nombre.",
                 codigo=_GATO + 'a = Gato("A")\nb = Gato("B")\nprint(a.nombre + b.nombre)', es_salida=True),
        escribir("Razona: ¿qué imprime?", "2", "Se llamó dos veces a sumar: n pasó de 0 a 2.",
                 codigo=c('''
                 class Contador:
                     def __init__(self):
                         self.n = 0

                     def sumar(self):
                         self.n += 1

                 c = Contador()
                 c.sumar()
                 c.sumar()
                 print(c.n)
                 '''), razon=True, es_salida=True),
        programa("Crea la clase Rectangulo con __init__(self, base, altura) y un método area() que DEVUELVA "
                 "base × altura. Pide base y altura, crea el objeto y muestra:\n\nÁrea: 12\n\n(para 3 y 4)",
                 [("3\n4", "Área: 12"), ("5\n5", "Área: 25")],
                 c('''
                 class Rectangulo:
                     def __init__(self, base, altura):
                         self.base = base
                         self.altura = altura

                     def area(self):
                         return self.base * self.altura

                 r = Rectangulo(int(input()), int(input()))
                 print(f"Área: {r.area()}")
                 '''), requiere=["class Rectangulo", "def area"]),
    ]),

    leccion("e13l2", "Métodos que cambian el objeto", [
        info("El objeto recuerda",
             "Los métodos pueden cambiar los atributos: el objeto recuerda su estado entre llamadas.",
             c('''
             class Alcancia:
                 def __init__(self):
                     self.dinero = 0

                 def guardar(self, cantidad):
                     self.dinero += cantidad

             a = Alcancia()
             a.guardar(5)
             a.guardar(10)
             print(a.dinero)
             ''')),
        info("Cada objeto es independiente",
             "Dos objetos de la misma clase NO comparten sus atributos: cada uno tiene los suyos.", None),
        escribir("¿Qué imprime?", "15", "Se guardan 5 y luego 10.",
                 codigo=c('''
                 class Alcancia:
                     def __init__(self):
                         self.dinero = 0
                     def guardar(self, x):
                         self.dinero += x
                 a = Alcancia()
                 a.guardar(5)
                 a.guardar(10)
                 print(a.dinero)
                 '''), es_salida=True),
        escribir("Razona: ¿qué imprime?", "7 1", "a y b son alcancías distintas: cada una guarda lo suyo.",
                 codigo=c('''
                 class Alcancia:
                     def __init__(self):
                         self.dinero = 0
                     def guardar(self, x):
                         self.dinero += x
                 a = Alcancia()
                 b = Alcancia()
                 a.guardar(7)
                 b.guardar(1)
                 print(a.dinero, b.dinero)
                 '''), razon=True, es_salida=True),
        escribir("Razona: ¿qué imprime?", "30",
                 "guardar(10) deja 15 y lo DEVUELVE; después a.dinero también vale 15: 15 + 15 = 30.",
                 codigo=c('''
                 class Alcancia:
                     def __init__(self):
                         self.dinero = 0
                     def guardar(self, x):
                         self.dinero += x
                         return self.dinero
                 a = Alcancia()
                 a.guardar(5)
                 print(a.guardar(10) + a.dinero)
                 '''), razon=True, es_salida=True),
        programa("Crea la clase Mascota con nombre y energia (empieza en 10). Métodos: jugar() resta 3 y "
                 "comer() suma 5. Pide el nombre y después una línea de acciones (jugar o comer, separadas "
                 "por espacios), ejecútalas y muestra:\n\nToby tiene energía 9\n\n(para Toby y «jugar jugar comer»)",
                 [("Toby\njugar jugar comer", "Toby tiene energía 9"), ("Rex\ncomer", "Rex tiene energía 15")],
                 c('''
                 class Mascota:
                     def __init__(self, nombre):
                         self.nombre = nombre
                         self.energia = 10

                     def jugar(self):
                         self.energia -= 3

                     def comer(self):
                         self.energia += 5

                 m = Mascota(input())
                 for accion in input().split():
                     if accion == "jugar":
                         m.jugar()
                     else:
                         m.comer()
                 print(f"{m.nombre} tiene energía {m.energia}")
                 '''), requiere=["class Mascota", "def jugar", "def comer"]),
    ]),

    leccion("e13l3", "__str__: cómo se muestra un objeto", [
        info("print de un objeto",
             "Si imprimes un objeto sin más, Python muestra algo raro como <__main__.Punto object at 0x...>. "
             "Con el método especial __str__ decides qué texto mostrar.",
             c('''
             class Punto:
                 def __init__(self, x, y):
                     self.x = x
                     self.y = y

                 def __str__(self):
                     return f"({self.x}, {self.y})"

             print(Punto(3, 4))
             ''')),
        info("__str__ devuelve texto",
             "__str__ debe DEVOLVER (return) un texto; no lo imprime. print y str() lo usan.", None),
        escribir("¿Qué imprime?", "Punto 3", "print usa lo que devuelve __str__.",
                 codigo=c('''
                 class P:
                     def __init__(self, n):
                         self.n = n
                     def __str__(self):
                         return f"Punto {self.n}"
                 print(P(3))
                 '''), es_salida=True),
        opcion("¿Qué imprime?", ["PPP P", "P3 P1", "PPP", "3 1"], 0,
               "print usa __str__ con cada objeto: «P» repetida 3 veces y 1 vez.",
               codigo='class P:\n    def __init__(self, n):\n        self.n = n\n    def __str__(self):\n        return "P" * self.n\n\nprint(P(3), P(1))',
               razon=True, es_salida=True),
        escribir("Razona: ¿qué imprime?", "Punto 5!", "str(P(5)) usa __str__ y luego se le suma «!».",
                 codigo=c('''
                 class P:
                     def __init__(self, n):
                         self.n = n
                     def __str__(self):
                         return f"Punto {self.n}"
                 print(str(P(5)) + "!")
                 '''), razon=True, es_salida=True),
        programa("Crea la clase Libro con titulo, autor y paginas, y un __str__ que devuelva:\n\n"
                 "«Matilda» de Roald Dahl (240 páginas)\n\nPide los 3 datos (título, autor, páginas) y "
                 "muestra el libro con print(libro).",
                 [("Matilda\nRoald Dahl\n240", "«Matilda» de Roald Dahl (240 páginas)"),
                  ("Momo\nMichael Ende\n304", "«Momo» de Michael Ende (304 páginas)")],
                 c('''
                 class Libro:
                     def __init__(self, titulo, autor, paginas):
                         self.titulo = titulo
                         self.autor = autor
                         self.paginas = paginas

                     def __str__(self):
                         return f"«{self.titulo}» de {self.autor} ({self.paginas} páginas)"

                 libro = Libro(input(), input(), int(input()))
                 print(libro)
                 '''), requiere=["class Libro", "__str__"]),
    ], minutos=3),

    leccion("e13l4", "Listas de objetos y atributos de clase", [
        info("Muchos objetos juntos",
             "Los objetos se pueden guardar en una lista y recorrer.",
             c('''
             class Estudiante:
                 def __init__(self, nombre, nota):
                     self.nombre = nombre
                     self.nota = nota

             curso = [Estudiante("Ana", 9), Estudiante("Leo", 6), Estudiante("Mia", 8)]
             mejor = max(curso, key=lambda e: e.nota)
             print(mejor.nombre)
             ''')),
        info("Atributos de clase",
             "Un atributo escrito directamente en la clase (no en self) es COMPARTIDO por todos los objetos.",
             c('''
             class Estudiante:
                 escuela = "PyAventura"

                 def __init__(self, nombre):
                     self.nombre = nombre

             print(Estudiante("Ana").escuela)
             ''')),
        escribir("Razona: ¿qué imprime?", "CodeLeo",
                 "escuela es compartido: al cambiarlo en la clase, cambia para todos los objetos. b.n es «Leo».",
                 codigo=c('''
                 class E:
                     escuela = "Py"
                     def __init__(self, n):
                         self.n = n
                 a = E("Ana")
                 b = E("Leo")
                 E.escuela = "Code"
                 print(a.escuela + b.n)
                 '''), razon=True, es_salida=True),
        escribir("¿Qué imprime?", ["['Ana', 'Leo']"], "La comprensión saca el nombre de cada objeto.",
                 codigo='class E:\n    def __init__(self, n):\n        self.n = n\nlista = [E("Ana"), E("Leo")]\nprint([e.n for e in lista])',
                 es_salida=True),
        escribir("Razona: ¿qué imprime?", "3", "Cada vez que se crea un objeto, total (compartido) suma 1.",
                 codigo=c('''
                 class C:
                     total = 0
                     def __init__(self):
                         C.total += 1
                 C()
                 C()
                 C()
                 print(C.total)
                 '''), razon=True, es_salida=True),
        programa("Crea la clase Producto con nombre y precio. Pide n y n líneas «nombre precio», crea una "
                 "lista de objetos Producto y muestra el más caro:\n\nMás caro: bici (300)",
                 [("3\npelota 20\nbici 300\nlibro 15", "Más caro: bici (300)"), ("1\nlapiz 2", "Más caro: lapiz (2)")],
                 c('''
                 class Producto:
                     def __init__(self, nombre, precio):
                         self.nombre = nombre
                         self.precio = precio

                 productos = []
                 for i in range(int(input())):
                     nombre, precio = input().split()
                     productos.append(Producto(nombre, int(precio)))
                 caro = max(productos, key=lambda p: p.precio)
                 print(f"Más caro: {caro.nombre} ({caro.precio})")
                 '''), requiere=["class Producto"]),
    ]),

    leccion("e13l5", "Objetos que trabajan juntos", [
        info("Un objeto que guarda otros objetos",
             "Un objeto puede tener una lista de otros objetos. Así se modelan cosas reales: un equipo "
             "con jugadores, una biblioteca con libros...",
             c('''
             class Jugador:
                 def __init__(self, nombre, goles):
                     self.nombre = nombre
                     self.goles = goles

             class Equipo:
                 def __init__(self, nombre):
                     self.nombre = nombre
                     self.jugadores = []

                 def agregar(self, jugador):
                     self.jugadores.append(jugador)

                 def total_goles(self):
                     return sum(j.goles for j in self.jugadores)

             rojo = Equipo("Rojo")
             rojo.agregar(Jugador("Ana", 3))
             rojo.agregar(Jugador("Leo", 2))
             print(rojo.total_goles())
             ''')),
        info("Métodos que comparan objetos",
             "Un método puede recibir OTRO objeto de la misma clase para compararse con él.",
             c('''
             class Caja:
                 def __init__(self, peso):
                     self.peso = peso

                 def mas_pesada_que(self, otra):
                     return self.peso > otra.peso

             print(Caja(5).mas_pesada_que(Caja(3)))
             ''')),
        escribir("¿Qué imprime?", "False True",
                 "Con el mismo peso, > da False: ninguna es MÁS pesada. 9 > 2 sí es True.",
                 codigo='class Caja:\n    def __init__(self, p):\n        self.p = p\n    def mas_pesada_que(self, o):\n        return self.p > o.p\nprint(Caja(2).mas_pesada_que(Caja(2)), Caja(9).mas_pesada_que(Caja(2)))',
                 es_salida=True),
        escribir("Razona: ¿qué imprime?", "2", "La lista del equipo tiene 2 jugadores después de agregar.",
                 codigo=c('''
                 class Equipo:
                     def __init__(self):
                         self.jugadores = []
                     def agregar(self, j):
                         self.jugadores.append(j)
                 e = Equipo()
                 e.agregar("Ana")
                 e.agregar("Leo")
                 print(len(e.jugadores))
                 '''), razon=True, es_salida=True),
        escribir("Razona: ¿qué imprime?", "350",
                 "La biblioteca guarda dos objetos Libro; total() suma sus páginas: 100 + 250.",
                 codigo=c('''
                 class Libro:
                     def __init__(self, paginas):
                         self.paginas = paginas
                 class Biblioteca:
                     def __init__(self):
                         self.libros = []
                     def total(self):
                         return sum([l.paginas for l in self.libros])
                 b = Biblioteca()
                 b.libros.append(Libro(100))
                 b.libros.append(Libro(250))
                 print(b.total())
                 '''), razon=True, es_salida=True),
        programa("Crea la clase Equipo con un método agregar(nombre, goles) que guarde los datos de cada "
                 "jugador y un método goleador() que DEVUELVA el nombre del que más goles tiene. Pide n y n "
                 "líneas «nombre goles» y muestra:\n\nGoleador: Leo\n\n(no habrá empates)",
                 [("3\nAna 3\nLeo 5\nMia 1", "Goleador: Leo"), ("1\nTeo 2", "Goleador: Teo")],
                 c('''
                 class Equipo:
                     def __init__(self):
                         self.goles = {}

                     def agregar(self, nombre, goles):
                         self.goles[nombre] = goles

                     def goleador(self):
                         return max(self.goles, key=lambda n: self.goles[n])

                 e = Equipo()
                 for i in range(int(input())):
                     nombre, goles = input().split()
                     e.agregar(nombre, int(goles))
                 print(f"Goleador: {e.goleador()}")
                 '''), requiere=["class Equipo", "def goleador"]),
    ], minutos=5),
]

EXAMEN_E13 = [
    escribir("¿Qué imprime?", "Toby saluda a Rex",
             "Se llama al método de b (Toby) y recibe a como otro: self.nombre es Toby y otro.nombre es Rex.",
             codigo=c('''
             class Perro:
                 def __init__(self, nombre):
                     self.nombre = nombre
                 def presentar(self, otro):
                     return self.nombre + " saluda a " + otro.nombre
             a = Perro("Rex")
             b = Perro("Toby")
             print(b.presentar(a))
             '''), es_salida=True),
    escribir("Razona: ¿qué imprime?", "4",
             "a subió dos veces (14) y b no subió (10): 14 - 10 = 4. Cada objeto guarda su propio v.",
             codigo=c('''
             class A:
                 def __init__(self):
                     self.v = 10
                 def subir(self):
                     self.v += 2
             a = A()
             b = A()
             a.subir()
             a.subir()
             print(a.v - b.v)
             '''), razon=True, es_salida=True),
    escribir("¿Qué imprime?", "[3]", "__str__ devuelve el número entre corchetes.",
             codigo='class N:\n    def __init__(self, n):\n        self.n = n\n    def __str__(self):\n        return f"[{self.n}]"\nprint(N(3))',
             es_salida=True),
    escribir("Razona: ¿qué imprime?", "1 2", "a y b son objetos distintos; cada uno sumó lo suyo.",
             codigo='class C:\n    def __init__(self):\n        self.n = 0\na = C()\nb = C()\na.n += 1\nb.n += 2\nprint(a.n, b.n)',
             razon=True, es_salida=True),
    programa("Crea la clase Circulo con radio, un método area() (3.14 × radio², redondeado a 2 decimales) "
             "y un __str__ que devuelva «Círculo de radio R». Pide el radio y muestra:\n\n"
             "Círculo de radio 2\nÁrea: 12.56",
             [("2", "Círculo de radio 2\nÁrea: 12.56"), ("10", "Círculo de radio 10\nÁrea: 314.0")],
             'class Circulo:\n    def __init__(self, radio):\n        self.radio = radio\n    def area(self):\n'
             '        return round(3.14 * self.radio ** 2, 2)\n    def __str__(self):\n        return f"Círculo de radio {self.radio}"\n\n'
             'c = Circulo(int(input()))\nprint(c)\nprint(f"Área: {c.area()}")',
             requiere=["class Circulo", "__str__"]),
    programa("Crea la clase Cuenta con titular y saldo 0, y métodos depositar(x) y retirar(x) (si no alcanza "
             "el saldo, no retira). Pide el titular y una línea de movimientos como «+50 -20 -100» "
             "(+ deposita, - retira) y muestra:\n\nAna: 30",
             [("Ana\n+50 -20 -100", "Ana: 30"), ("Leo\n+5", "Leo: 5")],
             'class Cuenta:\n    def __init__(self, titular):\n        self.titular = titular\n        self.saldo = 0\n'
             '    def depositar(self, x):\n        self.saldo += x\n    def retirar(self, x):\n        if x <= self.saldo:\n'
             '            self.saldo -= x\n\nc = Cuenta(input())\nfor m in input().split():\n    v = int(m)\n'
             '    if v > 0:\n        c.depositar(v)\n    else:\n        c.retirar(-v)\nprint(f"{c.titular}: {c.saldo}")',
             requiere=["class Cuenta"]),
]

RELAMPAGO_E13 = [
    rapida(QI, "jaja", "class P:\n    def __init__(self, n):\n        self.n = n * 2\nprint(P(\"ja\").n)", 20),
    rapida(QI, "2", "class C:\n    def __init__(self):\n        self.x = 1\nc = C()\nc.x += 1\nprint(c.x)", 20),
    rapida("¿Cuántas veces imprime hola?", ["2", "dos"], "class C:\n    def __init__(self):\n        print(\"hola\")\na = C()\nb = C()", 20, verificar=False),
    rapida(QI, "10", "class C:\n    def __init__(self, a, b):\n        self.s = a + b\nprint(C(2, 3).s * 2)", 20),
    rapida(QI, "HolaHola", "class S:\n    def __str__(self):\n        return \"Hola\"\nprint(str(S()) * 2)", 20),
    rapida(QI, "3", "class C:\n    def __init__(self):\n        self.x = 5\n    def f(self, x):\n        return self.x - x\nprint(C().f(2))", 25),
    rapida(QI, "7", "class C:\n    n = 3\na = C()\nC.n = 7\nprint(a.n)", 20),
    rapida(QI, "8", "class R:\n    def __init__(self, a):\n        self.a = a\n    def doble(self):\n        return self.a * 2\nprint(R(4).doble())", 20),
    rapida(QI, "2", "class C:\n    t = 0\n    def __init__(self):\n        C.t += 1\nC()\nC()\nprint(C.t)", 25),
    rapida(QI, "True", "class B:\n    def __init__(self, p):\n        self.p = p\nprint(B(5).p > B(2).p)", 20),
]

# ──────────────────────────────────────────────────────────────────────────
# SECCIÓN 14 · Herencia y más POO
# ──────────────────────────────────────────────────────────────────────────
_ANIMALES = c('''
class Animal:
    def __init__(self, nombre):
        self.nombre = nombre

    def hablar(self):
        return "..."

class Perro(Animal):
    def hablar(self):
        return "¡Guau!"
''') + "\n\n"

E14 = [
    leccion("e14l1", "Herencia: clases hijas", [
        info("Heredar de otra clase",
             "Una clase HIJA hereda todo lo de la clase PADRE (sus atributos y métodos) y puede agregar o "
             "cambiar cosas. Se escribe class Hija(Padre).",
             _ANIMALES + c('''
             toby = Perro("Toby")
             print(toby.nombre)
             print(toby.hablar())
             ''')),
        info("Sobrescribir métodos",
             "Si la hija define un método con el mismo nombre que el padre, se usa el de la hija. "
             "Si no lo define, se usa el del padre.",
             _ANIMALES + c('''
             print(Animal("x").hablar())
             print(Perro("y").hablar())
             ''')),
        escribir("¿Qué imprime?", "¡Guau!", "Perro sobrescribe hablar().",
                 codigo=_ANIMALES + 'print(Perro("Rex").hablar())', es_salida=True),
        escribir("¿Qué imprime?", "Rex", "Perro heredó __init__ de Animal, que guarda el nombre.",
                 codigo=_ANIMALES + 'print(Perro("Rex").nombre)', es_salida=True),
        opcion("Razona: ¿qué imprime?", ["AC", "BC", "CC", "Da un error"], 0,
               "B no define hola(), así que usa el de A. C sí lo define: AC.",
               codigo='class A:\n    def hola(self):\n        return "A"\nclass B(A):\n    pass\nclass C(B):\n    def hola(self):\n        return "C"\n\nprint(B().hola() + C().hola())',
               razon=True, es_salida=True),
        programa("Crea la clase Vehiculo con nombre y un método ruedas() que devuelva 4, y la clase hija "
                 "Moto que sobrescriba ruedas() para devolver 2. Pide un tipo (auto o moto) y un nombre, "
                 "crea el objeto correcto y muestra:\n\nRayo tiene 2 ruedas\n\n(para moto y Rayo)",
                 [("moto\nRayo", "Rayo tiene 2 ruedas"), ("auto\nFlecha", "Flecha tiene 4 ruedas")],
                 c('''
                 class Vehiculo:
                     def __init__(self, nombre):
                         self.nombre = nombre

                     def ruedas(self):
                         return 4

                 class Moto(Vehiculo):
                     def ruedas(self):
                         return 2

                 tipo = input()
                 nombre = input()
                 v = Moto(nombre) if tipo == "moto" else Vehiculo(nombre)
                 print(f"{v.nombre} tiene {v.ruedas()} ruedas")
                 '''), requiere=["class Moto(Vehiculo)"]),
    ], minutos=3),

    leccion("e14l2", "super(): aprovechar al padre", [
        info("Agregar datos en la hija",
             "Si la hija necesita más datos, define su propio __init__ y llama a super().__init__(...) "
             "para que el padre haga su parte.",
             c('''
             class Persona:
                 def __init__(self, nombre):
                     self.nombre = nombre

             class Estudiante(Persona):
                 def __init__(self, nombre, curso):
                     super().__init__(nombre)
                     self.curso = curso

             e = Estudiante("Ana", "7.º")
             print(e.nombre, e.curso)
             ''')),
        info("super() en otros métodos",
             "super() también sirve para usar un método del padre y agregarle algo.",
             c('''
             class Saludo:
                 def texto(self):
                     return "Hola"

             class SaludoAlegre(Saludo):
                 def texto(self):
                     return super().texto() + " :D"

             print(SaludoAlegre().texto())
             ''')),
        escribir("¿Qué imprime?", "Ana 7", "super().__init__ guardó el nombre y la hija, el curso.",
                 codigo=c('''
                 class P:
                     def __init__(self, n):
                         self.n = n
                 class E(P):
                     def __init__(self, n, c):
                         super().__init__(n)
                         self.c = c
                 e = E("Ana", 7)
                 print(e.n, e.c)
                 '''), es_salida=True),
        escribir("¿Qué imprime?", "Hola!!", "La hija usa el texto del padre y le agrega «!!».",
                 codigo='class A:\n    def t(self):\n        return "Hola"\nclass B(A):\n    def t(self):\n        return super().t() + "!!"\nprint(B().t())',
                 es_salida=True),
        opcion("¿Qué pasa al ejecutar este código?",
               ["Da un error: e no tiene el atributo nombre", "Imprime Ana", "Imprime 7", "Imprime None"], 0,
               "El __init__ de la hija reemplaza al del padre. Como no llama a super().__init__(nombre), nadie guarda el nombre.",
               codigo='class P:\n    def __init__(self, nombre):\n        self.nombre = nombre\nclass E(P):\n    def __init__(self, nombre, curso):\n        self.curso = curso\n\ne = E("Ana", 7)\nprint(e.nombre)',
               razon=True),
        programa("Crea Empleado(nombre, sueldo) con un método info() que devuelva «Ana gana 1000», y la "
                 "hija Jefe(nombre, sueldo, bono) que use super().__init__ y cuyo info() devuelva lo del "
                 "padre más « + bono 500». Pide nombre, sueldo y bono, crea un Jefe y muestra info().\n\n"
                 "Ejemplo: Ana, 1000 y 500 → Ana gana 1000 + bono 500",
                 [("Ana\n1000\n500", "Ana gana 1000 + bono 500"), ("Leo\n800\n0", "Leo gana 800 + bono 0")],
                 c('''
                 class Empleado:
                     def __init__(self, nombre, sueldo):
                         self.nombre = nombre
                         self.sueldo = sueldo

                     def info(self):
                         return f"{self.nombre} gana {self.sueldo}"

                 class Jefe(Empleado):
                     def __init__(self, nombre, sueldo, bono):
                         super().__init__(nombre, sueldo)
                         self.bono = bono

                     def info(self):
                         return super().info() + f" + bono {self.bono}"

                 j = Jefe(input(), int(input()), int(input()))
                 print(j.info())
                 '''), requiere=["super()", "class Jefe(Empleado)"]),
    ]),

    leccion("e14l3", "Polimorfismo: misma orden, distinto resultado", [
        info("Una lista de objetos distintos",
             "Polimorfismo significa que objetos de clases distintas responden al MISMO método, cada uno "
             "a su manera. Puedes recorrerlos sin preguntar de qué clase son.",
             c('''
             class Cuadrado:
                 def __init__(self, lado):
                     self.lado = lado
                 def area(self):
                     return self.lado ** 2

             class Triangulo:
                 def __init__(self, base, altura):
                     self.base = base
                     self.altura = altura
                 def area(self):
                     return self.base * self.altura / 2

             figuras = [Cuadrado(3), Triangulo(4, 5)]
             for f in figuras:
                 print(f.area())
             ''')),
        info("¿Por qué es útil?",
             "Puedes agregar nuevas clases (Círculo, Rombo...) sin cambiar el bucle que las usa.", None),
        escribir("¿Qué imprime?", "Miau", "La lista tiene un Perro y un Gato; el último es el Gato.",
                 codigo=c('''
                 class Perro:
                     def hablar(self):
                         return "Guau"
                 class Gato:
                     def hablar(self):
                         return "Miau"
                 animales = [Perro(), Gato()]
                 print(animales[-1].hablar())
                 '''), es_salida=True),
        escribir("Razona: ¿qué imprime?", "13", "Cuadrado(3) → 9 y Cuadrado(2) → 4: 9 + 4 = 13.",
                 codigo=c('''
                 class Cuadrado:
                     def __init__(self, l):
                         self.l = l
                     def area(self):
                         return self.l ** 2
                 print(sum(f.area() for f in [Cuadrado(3), Cuadrado(2)]))
                 '''), razon=True, es_salida=True),
        escribir("Razona: ¿qué imprime?", "22",
                 "Cada objeto responde valor() a su manera: 10 + 1 + 1 + 10 = 22.",
                 codigo=c('''
                 class Moneda:
                     def valor(self):
                         return 1
                 class Billete:
                     def valor(self):
                         return 10
                 bolsa = [Billete(), Moneda(), Moneda(), Billete()]
                 print(sum([x.valor() for x in bolsa]))
                 '''), razon=True, es_salida=True),
        programa("Crea las clases Cuadrado(lado) y Rectangulo(base, altura), las dos con un método area(). "
                 "Pide n y n líneas con la figura: «cuadrado 3» o «rectangulo 2 5». Guarda los objetos en una "
                 "lista y muestra la suma de todas las áreas:\n\nÁrea total: 19\n\n(para cuadrado 3 y rectangulo 2 5)",
                 [("2\ncuadrado 3\nrectangulo 2 5", "Área total: 19"), ("1\ncuadrado 1", "Área total: 1")],
                 c('''
                 class Cuadrado:
                     def __init__(self, lado):
                         self.lado = lado
                     def area(self):
                         return self.lado ** 2

                 class Rectangulo:
                     def __init__(self, base, altura):
                         self.base = base
                         self.altura = altura
                     def area(self):
                         return self.base * self.altura

                 figuras = []
                 for i in range(int(input())):
                     partes = input().split()
                     if partes[0] == "cuadrado":
                         figuras.append(Cuadrado(int(partes[1])))
                     else:
                         figuras.append(Rectangulo(int(partes[1]), int(partes[2])))
                 print(f"Área total: {sum(f.area() for f in figuras)}")
                 '''), requiere=["class Cuadrado", "class Rectangulo"]),
    ]),

    leccion("e14l4", "Métodos especiales: comparar y medir", [
        info("Comparar objetos",
             "__eq__ define qué significa == entre objetos y __lt__ qué significa < (y así sorted puede "
             "ordenarlos).",
             c('''
             class Carta:
                 def __init__(self, valor):
                     self.valor = valor
                 def __lt__(self, otra):
                     return self.valor < otra.valor
                 def __eq__(self, otra):
                     return self.valor == otra.valor

             print(Carta(3) < Carta(7))
             print(Carta(5) == Carta(5))
             mano = sorted([Carta(9), Carta(2), Carta(5)])
             print([c.valor for c in mano])
             ''')),
        info("len() y isinstance",
             "__len__ hace que len(objeto) funcione. isinstance(objeto, Clase) dice si un objeto es de "
             "esa clase (o de una hija).",
             c('''
             class Mochila:
                 def __init__(self):
                     self.cosas = ["lápiz", "libro"]
                 def __len__(self):
                     return len(self.cosas)

             print(len(Mochila()))
             print(isinstance(Mochila(), Mochila))
             ''')),
        escribir("¿Qué imprime?", "True", "__eq__ compara los valores: 5 == 5.",
                 codigo='class C:\n    def __init__(self, v):\n        self.v = v\n    def __eq__(self, o):\n        return self.v == o.v\nprint(C(5) == C(5))',
                 es_salida=True),
        escribir("¿Qué imprime?", ["[2, 5, 9]", "[2,5,9]"], "sorted usa __lt__ para ordenar las cartas.",
                 codigo='class C:\n    def __init__(self, v):\n        self.v = v\n    def __lt__(self, o):\n        return self.v < o.v\nprint([c.v for c in sorted([C(9), C(2), C(5)])])',
                 es_salida=True),
        escribir("Razona: ¿qué imprime?", "True", "Perro es hija de Animal, así que un Perro también es un Animal.",
                 codigo="class Animal:\n    pass\nclass Perro(Animal):\n    pass\nprint(isinstance(Perro(), Animal))",
                 razon=True, es_salida=True),
        programa("Crea la clase Jugador(nombre, puntos) con __lt__ (compara por puntos) y __str__ "
                 "(«Ana: 50»). Pide n y n líneas «nombre puntos», ordena la lista con sorted() SIN key y "
                 "muestra cada jugador de MENOR a mayor puntaje.\n\nEjemplo: 2 / Ana 50 / Leo 20 → \nLeo: 20\nAna: 50",
                 [("2\nAna 50\nLeo 20", "Leo: 20\nAna: 50"), ("3\nA 3\nB 1\nC 2", "B: 1\nC: 2\nA: 3")],
                 c('''
                 class Jugador:
                     def __init__(self, nombre, puntos):
                         self.nombre = nombre
                         self.puntos = puntos

                     def __lt__(self, otro):
                         return self.puntos < otro.puntos

                     def __str__(self):
                         return f"{self.nombre}: {self.puntos}"

                 jugadores = []
                 for i in range(int(input())):
                     n, p = input().split()
                     jugadores.append(Jugador(n, int(p)))
                 for j in sorted(jugadores):
                     print(j)
                 '''), requiere=["__lt__", "__str__"]),
    ], minutos=5),

    leccion("e14l5", "Tus propias excepciones", [
        info("Lanzar errores con raise",
             "raise lanza un error a propósito cuando algo no está bien. Así avisas a quien usa tu código.",
             c('''
             def dividir(a, b):
                 if b == 0:
                     raise ValueError("No se puede dividir entre 0")
                 return a / b

             try:
                 dividir(5, 0)
             except ValueError as e:
                 print("Error:", e)
             ''')),
        info("Crear tu propia excepción (con herencia)",
             "Una excepción propia es una clase hija de Exception. try/except también tiene else (si no "
             "hubo error) y finally (se ejecuta siempre).",
             c('''
             class SaldoInsuficiente(Exception):
                 pass

             def retirar(saldo, cantidad):
                 if cantidad > saldo:
                     raise SaldoInsuficiente("No te alcanza")
                 return saldo - cantidad

             try:
                 print(retirar(10, 50))
             except SaldoInsuficiente as e:
                 print("Ups:", e)
             finally:
                 print("Gracias por usar el banco")
             ''')),
        escribir("¿Qué imprime?", "Error: negativo", "raise lanza el ValueError y except lo atrapa.",
                 codigo='try:\n    raise ValueError("negativo")\nexcept ValueError as e:\n    print("Error:", e)',
                 es_salida=True),
        escribir("Razona: ¿cuántas líneas imprime?", ["2", "dos"],
                 "No hay error: se ejecutan el else («ok») y el finally («fin»).",
                 codigo='try:\n    x = 1\nexcept ValueError:\n    print("error")\nelse:\n    print("ok")\nfinally:\n    print("fin")',
                 razon=True),
        escribir("Razona: ¿qué imprime?", "mío uy",
                 "MiError no es un ValueError, así que el primer except no lo atrapa; el segundo sí, y e trae el mensaje «uy».",
                 codigo=c('''
                 class MiError(Exception):
                     pass
                 try:
                     raise MiError("uy")
                 except ValueError:
                     print("valor")
                 except MiError as e:
                     print("mío", e)
                 '''), razon=True, es_salida=True),
        programa("Crea la excepción EdadInvalida (hija de Exception) y una función validar(edad) que la "
                 "lance si la edad es menor que 0 o mayor que 120. Pide una edad y muestra «Edad válida» o "
                 "«Edad inválida: 150» (con la edad).",
                 [("12", "Edad válida"), ("150", "Edad inválida: 150"), ("-3", "Edad inválida: -3")],
                 c('''
                 class EdadInvalida(Exception):
                     pass

                 def validar(edad):
                     if edad < 0 or edad > 120:
                         raise EdadInvalida(edad)

                 edad = int(input())
                 try:
                     validar(edad)
                     print("Edad válida")
                 except EdadInvalida:
                     print(f"Edad inválida: {edad}")
                 '''), requiere=["class EdadInvalida(Exception)", "raise"]),
    ]),
]

EXAMEN_E14 = [
    escribir("¿Qué imprime?", "...", "Gato no define hablar(): usa el de Animal.",
             codigo=_ANIMALES + 'class Gato(Animal):\n    pass\n\nprint(Gato("Misu").hablar())', es_salida=True),
    escribir("¿Qué imprime?", "10", "super().valor() da 5 y la hija lo duplica.",
             codigo='class A:\n    def valor(self):\n        return 5\nclass B(A):\n    def valor(self):\n        return super().valor() * 2\nprint(B().valor())',
             razon=True, es_salida=True),
    escribir("¿Qué imprime?", "20",
             "__len__ devuelve cuántas cosas hay en la lista (2), así que len(m) * 10 = 20.",
             codigo=c('''
             class Mochila:
                 def __init__(self):
                     self.cosas = []
                 def __len__(self):
                     return len(self.cosas)
             m = Mochila()
             m.cosas.append("lápiz")
             m.cosas.append("libro")
             print(len(m) * 10)
             '''), es_salida=True),
    escribir("¿Qué imprime?", "atrapado", "MiError hereda de Exception: except Exception lo atrapa.",
             codigo='class MiError(Exception):\n    pass\ntry:\n    raise MiError()\nexcept Exception:\n    print("atrapado")',
             es_salida=True),
    programa("Crea la clase Animal(nombre) con sonido() que devuelva «...» y las hijas Perro («Guau») y Vaca "
             "(«Muu»). Pide una línea de animales como «perro vaca perro» y muestra el sonido de cada uno, "
             "uno por línea.",
             [("perro vaca perro", "Guau\nMuu\nGuau"), ("vaca", "Muu")],
             'class Animal:\n    def __init__(self, nombre):\n        self.nombre = nombre\n    def sonido(self):\n        return "..."\n'
             'class Perro(Animal):\n    def sonido(self):\n        return "Guau"\nclass Vaca(Animal):\n    def sonido(self):\n        return "Muu"\n\n'
             'for a in input().split():\n    animal = Perro(a) if a == "perro" else Vaca(a)\n    print(animal.sonido())',
             requiere=["class Perro(Animal)", "class Vaca(Animal)"]),
    programa("Crea la excepción SinStock (hija de Exception) y una función vender(stock, cantidad) que la "
             "lance si cantidad > stock y, si no, devuelva el stock que queda. Pide stock y cantidad y "
             "muestra «Quedan 3» o «Sin stock suficiente».",
             [("10\n7", "Quedan 3"), ("2\n5", "Sin stock suficiente")],
             'class SinStock(Exception):\n    pass\n\ndef vender(stock, cantidad):\n    if cantidad > stock:\n        raise SinStock()\n'
             '    return stock - cantidad\n\ntry:\n    print(f"Quedan {vender(int(input()), int(input()))}")\nexcept SinStock:\n'
             '    print("Sin stock suficiente")', requiere=["class SinStock(Exception)", "raise"]),
]

RELAMPAGO_E14 = [
    rapida(QI, "B", 'class A:\n    def f(self):\n        return "A"\nclass B(A):\n    def f(self):\n        return "B"\nprint(B().f())', 20),
    rapida(QI, "A", 'class A:\n    def f(self):\n        return "A"\nclass B(A):\n    pass\nprint(B().f())', 20),
    rapida(QI, "10", "class A:\n    def f(self):\n        return 2\nclass B(A):\n    def f(self):\n        return super().f() * 5\nprint(B().f())", 25),
    rapida(QI, "True", "class A:\n    pass\nclass B(A):\n    pass\nprint(isinstance(B(), A))", 20),
    rapida(QI, "False", "class A:\n    pass\nclass B(A):\n    pass\nprint(isinstance(A(), B))", 20),
    rapida(QI, "b", "try:\n    raise ValueError(\"x\")\n    print(\"a\")\nexcept ValueError:\n    print(\"b\")", 20),
    rapida("¿Cuántas líneas imprime?", ["3", "tres"], "try:\n    print(\"a\")\nexcept ValueError:\n    print(\"b\")\nelse:\n    print(\"c\")\nfinally:\n    print(\"d\")", 25, verificar=False),
    rapida(QI, "4", "class C:\n    def __len__(self):\n        return 2\nprint(len(C()) + len([C(), C()]))", 25),
    rapida(QI, "5", "try:\n    x = 1 / 0\nexcept ZeroDivisionError:\n    x = 0\nfinally:\n    x = x + 5\nprint(x)", 25),
    rapida(QI, "False", "class C:\n    def __init__(self, v):\n        self.v = v\n    def __lt__(self, o):\n        return self.v > o.v\nprint(C(1) < C(2))", 25),
]

# ──────────────────────────────────────────────────────────────────────────
# SECCIÓN 15 · Algoritmos: buscar y ordenar
# ──────────────────────────────────────────────────────────────────────────
E15 = [
    leccion("e15l1", "Búsqueda lineal", [
        info("¿Qué es un algoritmo?",
             "Un algoritmo es una receta paso a paso para resolver un problema. La búsqueda LINEAL revisa "
             "los elementos uno por uno, desde el principio, hasta encontrar lo que busca.",
             c('''
             def buscar(lista, x):
                 for i in range(len(lista)):
                     if lista[i] == x:
                         return i
                 return -1

             print(buscar([7, 3, 9, 4], 9))
             print(buscar([7, 3, 9, 4], 5))
             ''')),
        info("Contar pasos",
             "Para comparar algoritmos se cuentan los PASOS (comparaciones). Si el elemento está al final "
             "o no está, la búsqueda lineal revisa TODA la lista.", None),
        escribir("¿Qué imprime?", "1",
                 "return termina la función en el PRIMER 9 que encuentra: la posición 1.",
                 codigo="def buscar(l, x):\n    for i in range(len(l)):\n        if l[i] == x:\n            return i\n    return -1\n\nprint(buscar([4, 9, 2, 9], 9))",
                 es_salida=True),
        escribir("¿Qué imprime?", "-1", "El 5 no está: la función llega al final y devuelve -1.",
                 codigo="def buscar(l, x):\n    for i in range(len(l)):\n        if l[i] == x:\n            return i\n    return -1\n\nprint(buscar([7, 3, 9, 4], 5))",
                 es_salida=True),
        escribir("Razona: con búsqueda lineal en [8, 3, 5, 3, 9] buscas primero el 3 y después el 7. "
                 "¿Cuántas comparaciones se hacen EN TOTAL?", ["7", "siete"],
                 "El 3 aparece en la segunda comparación (2). El 7 no está: revisa los 5. 2 + 5 = 7.", razon=True),
        programa("Pide números en una línea y después un número a buscar. Con una búsqueda lineal (un for, "
                 "sin usar index ni in), muestra la posición y cuántas comparaciones hizo:\n\n"
                 "Posición: 2\nComparaciones: 3\n\nSi no está: «No está» y las comparaciones (todas).",
                 [("7 3 9 4\n9", "Posición: 2\nComparaciones: 3"), ("7 3 9 4\n5", "No está\nComparaciones: 4"),
                  ("1 2\n1", "Posición: 0\nComparaciones: 1")],
                 c('''
                 lista = [int(x) for x in input().split()]
                 buscado = int(input())
                 comparaciones = 0
                 posicion = -1
                 for i in range(len(lista)):
                     comparaciones += 1
                     if lista[i] == buscado:
                         posicion = i
                         break
                 if posicion == -1:
                     print("No está")
                 else:
                     print(f"Posición: {posicion}")
                 print(f"Comparaciones: {comparaciones}")
                 '''), requiere=["for"], pista="Suma 1 a un contador en cada vuelta y usa break al encontrarlo."),
    ], minutos=4),

    leccion("e15l2", "Búsqueda binaria: partir a la mitad", [
        info("Adivina el número",
             "Si la lista está ORDENADA, se puede buscar mucho más rápido: miras el elemento del MEDIO; "
             "si el buscado es mayor, descartas la mitad izquierda; si es menor, la derecha. Un número "
             "del 1 al 100 se encuentra en 7 intentos como máximo.",
             c('''
             def binaria(lista, x):
                 izq, der = 0, len(lista) - 1
                 while izq <= der:
                     medio = (izq + der) // 2
                     if lista[medio] == x:
                         return medio
                     elif lista[medio] < x:
                         izq = medio + 1
                     else:
                         der = medio - 1
                 return -1

             print(binaria([1, 3, 5, 7, 9, 11, 13], 11))
             ''')),
        info("¿Por qué es tan rápida?",
             "Cada paso descarta la MITAD. Con 1000 elementos, como mucho hacen falta unos 10 pasos "
             "(1000 → 500 → 250 → ... → 1). Pero ojo: ¡la lista tiene que estar ordenada!", None),
        escribir("¿Qué imprime?", "5", "El 11 está en la posición 5.",
                 codigo="def binaria(l, x):\n    izq, der = 0, len(l) - 1\n    while izq <= der:\n        m = (izq + der) // 2\n        if l[m] == x:\n            return m\n        elif l[m] < x:\n            izq = m + 1\n        else:\n            der = m - 1\n    return -1\n\nprint(binaria([1, 3, 5, 7, 9, 11, 13], 11))",
                 es_salida=True),
        escribir("Razona: la lista está DESORDENADA. ¿Qué imprime?", "-1",
                 "Mira el 9 (medio): 1 < 9, descarta la derecha. Mira el 5: 1 < 5, descarta otra vez y no queda nada. "
                 "El 1 sí estaba, pero desordenada la binaria no lo encuentra.",
                 codigo="def binaria(l, x):\n    izq, der = 0, len(l) - 1\n    while izq <= der:\n        m = (izq + der) // 2\n        if l[m] == x:\n            return m\n        elif l[m] < x:\n            izq = m + 1\n        else:\n            der = m - 1\n    return -1\n\nprint(binaria([5, 1, 9, 3, 7], 1))",
                 razon=True, es_salida=True),
        escribir("Razona: adivinas un número del 1 al 16 partiendo siempre a la mitad. ¿Cuántas preguntas "
                 "necesitas como máximo para quedarte con un solo número?", ["4", "cuatro"],
                 "16 → 8 → 4 → 2 → 1: son 4 divisiones.", razon=True),
        programa("Pide números ORDENADOS en una línea y un número a buscar. Usa búsqueda binaria y muestra "
                 "en cuántos pasos (cuántas veces miraste un «medio») lo encontraste, o «No está» con los pasos.\n\n"
                 "Ejemplo: 1 3 5 7 9 11 13 y 11 → Encontrado en 2 pasos",
                 [("1 3 5 7 9 11 13\n11", "Encontrado en 2 pasos"), ("1 3 5 7 9 11 13\n7", "Encontrado en 1 pasos"),
                  ("2 4 6 8\n5", "No está (2 pasos)")],
                 c('''
                 l = [int(x) for x in input().split()]
                 x = int(input())
                 izq, der = 0, len(l) - 1
                 pasos = 0
                 encontrado = False
                 while izq <= der:
                     medio = (izq + der) // 2
                     pasos += 1
                     if l[medio] == x:
                         encontrado = True
                         break
                     elif l[medio] < x:
                         izq = medio + 1
                     else:
                         der = medio - 1
                 if encontrado:
                     print(f"Encontrado en {pasos} pasos")
                 else:
                     print(f"No está ({pasos} pasos)")
                 '''), requiere=["while"],
                 pista="medio = (izq + der) // 2. Cuenta un paso cada vez que calculas un medio."),
    ]),

    leccion("e15l3", "Ordenamiento burbuja", [
        info("Ordenar intercambiando vecinos",
             "El ordenamiento BURBUJA recorre la lista comparando cada par de vecinos: si están al revés, "
             "los intercambia. Repite hasta que no haya más cambios. Los números grandes «suben» al final "
             "como burbujas.",
             c('''
             l = [5, 2, 4, 1]
             for vuelta in range(len(l) - 1):
                 for i in range(len(l) - 1):
                     if l[i] > l[i + 1]:
                         l[i], l[i + 1] = l[i + 1], l[i]
                 print(l)
             ''')),
        info("Contar intercambios",
             "El número de intercambios mide cuán «desordenada» estaba la lista. Una lista ya ordenada "
             "necesita 0 intercambios.", None),
        escribir("Razona: ¿cómo queda la lista después de la PRIMERA vuelta de burbuja? (escríbela como lista)",
                 ["[2, 4, 1, 5]", "[2,4,1,5]"], "5 > 2 cambia, 5 > 4 cambia, 5 > 1 cambia: el 5 llega al final.",
                 codigo="l = [5, 2, 4, 1]\nfor i in range(len(l) - 1):\n    if l[i] > l[i + 1]:\n        l[i], l[i + 1] = l[i + 1], l[i]\nprint(l)",
                 razon=True, es_salida=True),
        escribir("Razona: ¿cuántos intercambios hace burbuja para ordenar [3, 2, 1]?", ["3", "tres"],
                 "1.ª vuelta: 3↔2 y 3↔1 → [2, 1, 3]. 2.ª vuelta: 2↔1 → [1, 2, 3]. En total, 3.", razon=True),
        opcion("Después de UNA sola vuelta de burbuja, ¿qué se puede asegurar?",
               ["El mayor quedó al final", "El menor quedó al principio", "La lista quedó ordenada", "Nada"], 0,
               "El mayor se va empujando hasta el final en esa vuelta. El menor solo avanza una posición por vuelta.",
               razon=True),
        programa("Pide números en una línea, ordénalos con el algoritmo BURBUJA (sin sorted ni sort) y muestra "
                 "la lista ordenada y cuántos intercambios hiciste:\n\n[1, 2, 4, 5]\nIntercambios: 5\n\n(para 5 2 4 1)",
                 [("5 2 4 1", "[1, 2, 4, 5]\nIntercambios: 5"), ("1 2 3", "[1, 2, 3]\nIntercambios: 0"),
                  ("3 2 1", "[1, 2, 3]\nIntercambios: 3")],
                 c('''
                 l = [int(x) for x in input().split()]
                 cambios = 0
                 for vuelta in range(len(l) - 1):
                     for i in range(len(l) - 1):
                         if l[i] > l[i + 1]:
                             l[i], l[i + 1] = l[i + 1], l[i]
                             cambios += 1
                 print(l)
                 print(f"Intercambios: {cambios}")
                 '''), requiere=["for"], pista="Dos for anidados; cuenta cada vez que intercambias."),
    ]),

    leccion("e15l4", "Ordenamiento por selección", [
        info("Elegir el menor cada vez",
             "El ordenamiento por SELECCIÓN busca el menor de lo que falta ordenar y lo pone al principio. "
             "Después busca el siguiente menor, y así.",
             c('''
             l = [64, 25, 12, 22]
             for i in range(len(l)):
                 menor = i
                 for j in range(i + 1, len(l)):
                     if l[j] < l[menor]:
                         menor = j
                 l[i], l[menor] = l[menor], l[i]
                 print(l)
             ''')),
        info("Comparar algoritmos",
             "Burbuja y selección hacen muchas comparaciones (con 100 elementos, unas 5000). Por eso Python "
             "usa un algoritmo mucho más rápido en sorted().", None),
        escribir("Razona: ¿cómo queda [64, 25, 12, 22] después de DOS vueltas de selección? (escríbela como lista)",
                 ["[12, 22, 64, 25]", "[12,22,64,25]"],
                 "1.ª vuelta: el menor (12) cambia con el 64 → [12, 25, 64, 22]. 2.ª: el menor de lo que falta (22) "
                 "cambia con el 25 → [12, 22, 64, 25].", razon=True),
        escribir("¿Qué imprime?", ["[12, 25, 64, 22]", "[12,25,64,22]"], "Se intercambian el 64 y el 12.",
                 codigo="l = [64, 25, 12, 22]\nm = l.index(min(l))\nl[0], l[m] = l[m], l[0]\nprint(l)",
                 es_salida=True),
        escribir("Razona: selección con 5 números compara 4 veces en la 1.ª vuelta, 3 en la 2.ª, y así. "
                 "¿Cuántas comparaciones hace en total?", ["10", "diez"],
                 "4 + 3 + 2 + 1 = 10.", razon=True),
        programa("Pide números en una línea y ordénalos de MAYOR a menor con el algoritmo de SELECCIÓN "
                 "(buscando cada vez el mayor; sin sorted ni sort). Muestra la lista.\n\nEjemplo: 3 9 1 5 → [9, 5, 3, 1]",
                 [("3 9 1 5", "[9, 5, 3, 1]"), ("1", "[1]"), ("2 2 7", "[7, 2, 2]")],
                 c('''
                 l = [int(x) for x in input().split()]
                 for i in range(len(l)):
                     mayor = i
                     for j in range(i + 1, len(l)):
                         if l[j] > l[mayor]:
                             mayor = j
                     l[i], l[mayor] = l[mayor], l[i]
                 print(l)
                 '''), requiere=["for"]),
    ], minutos=4),

    leccion("e15l5", "Pensar en eficiencia", [
        info("¿Cuántos pasos hace mi programa?",
             "Un bucle sobre n elementos hace unos n pasos. Dos bucles anidados hacen n × n. Con n = 1000, "
             "eso es la diferencia entre 1000 y 1 000 000 de pasos.",
             c('''
             n = 1000
             pasos_un_bucle = n
             pasos_dos_bucles = n * n
             print(pasos_un_bucle, pasos_dos_bucles)
             ''')),
        info("Elegir la herramienta correcta",
             "Buscar en una lista revisa uno por uno; buscar en un set o un diccionario es casi instantáneo. "
             "¡Elegir bien la estructura de datos hace programas más rápidos!", None),
        escribir("Razona: ¿qué imprime?", "45",
                 "El bucle de adentro da 0, 1, 2, ..., 9 vueltas: 0 + 1 + ... + 9 = 45.",
                 codigo="c = 0\nfor i in range(10):\n    for j in range(i):\n        c += 1\nprint(c)",
                 razon=True, es_salida=True),
        opcion("Tienes una lista de 1 millón de nombres y debes revisar si están 1000 nombres nuevos. ¿Qué es más rápido?",
               ["Convertir la lista en set una vez y buscar con in", "Buscar cada nombre con in en la lista",
                "Ordenar la lista con burbuja y buscar", "Da lo mismo"], 0,
               "En la lista, cada búsqueda puede revisar un millón de nombres. Crear el set cuesta una vez y "
               "después cada búsqueda es casi instantánea.", razon=True),
        escribir("Razona: la búsqueda binaria en una lista ordenada de 1024 elementos, ¿cuántos pasos necesita "
                 "como máximo? (1024 → 512 → ... → 1)", ["10", "11"],
                 "1024 se puede partir a la mitad 10 veces hasta llegar a 1 (como mucho 11 miradas).", razon=True),
        programa("Pide números en una línea y muestra si hay algún número REPETIDO («Hay repetidos» o «Todos "
                 "distintos»). Hazlo de forma eficiente: con un set y UN solo bucle (no compares todos contra todos).",
                 [("3 8 1 8", "Hay repetidos"), ("1 2 3", "Todos distintos"), ("5", "Todos distintos")],
                 c('''
                 vistos = set()
                 repetido = False
                 for x in input().split():
                     if x in vistos:
                         repetido = True
                         break
                     vistos.add(x)
                 print("Hay repetidos" if repetido else "Todos distintos")
                 '''), requiere=["set"],
                 pista="Guarda en un set lo que ya viste; si un número ya está en el set, hay repetido."),
    ]),
]

EXAMEN_E15 = [
    escribir("¿Qué imprime?", "3", "El 4 está en la posición 3.",
             codigo="l = [7, 3, 9, 4]\nfor i in range(len(l)):\n    if l[i] == 4:\n        print(i)", es_salida=True),
    escribir("Razona: con búsqueda binaria en [2, 4, 6, 8, 10, 12, 14] buscando 14, ¿qué número se mira PRIMERO?",
             "8", "El medio de 7 elementos es la posición 3, donde está el 8.", razon=True),
    escribir("¿Qué imprime?", ["[1, 3, 5]", "[1,3,5]"], "Solo una pasada: 3 > 1 cambia; 3 < 5 no cambia.",
             codigo="l = [3, 1, 5]\nfor i in range(len(l) - 1):\n    if l[i] > l[i + 1]:\n        l[i], l[i + 1] = l[i + 1], l[i]\nprint(l)",
             es_salida=True),
    escribir("Razona: una lista ordenada tiene 1 000 000 de números. ¿Cuántas miradas necesita, como "
             "máximo, la búsqueda binaria? (2 elevado a 20 es 1 048 576)", ["20", "veinte"],
             "Cada mirada parte la lista a la mitad; 20 mitades bastan para 1 048 576 elementos.", razon=True),
    programa("Pide números en una línea y muestra el SEGUNDO más grande (distinto del mayor), recorriendo la "
             "lista UNA sola vez y sin sorted. Si no existe, muestra «No hay».\n\nEjemplo: 4 9 2 7 → 7",
             [("4 9 2 7", "7"), ("5 5", "No hay"), ("1 3", "1")],
             c('''
             mayor = None
             segundo = None
             for x in map(int, input().split()):
                 if mayor is None or x > mayor:
                     if mayor is not None:
                         segundo = mayor
                     mayor = x
                 elif x < mayor and (segundo is None or x > segundo):
                     segundo = x
             print("No hay" if segundo is None else segundo)
             '''), pista="Lleva dos variables: el mayor y el segundo; actualízalas en cada número."),
    programa("Pide números en una línea y ordénalos de menor a mayor con BURBUJA (sin sorted ni sort). "
             "Muestra la lista.\n\nEjemplo: 4 1 3 → [1, 3, 4]",
             [("4 1 3", "[1, 3, 4]"), ("9", "[9]"), ("2 1 2", "[1, 2, 2]")],
             "l = [int(x) for x in input().split()]\nfor v in range(len(l)):\n    for i in range(len(l) - 1):\n"
             "        if l[i] > l[i + 1]:\n            l[i], l[i + 1] = l[i + 1], l[i]\nprint(l)", requiere=["for"]),
]

RELAMPAGO_E15 = [
    rapida("Búsqueda binaria en [1, 3, 5, 7, 9]: ¿qué número mira primero?", ["5"], segundos=15),
    rapida(QI, ["[2, 1, 3]", "[2,1,3]"], "l = [3, 1, 2]\nl[0], l[2] = l[2], l[0]\nprint(l)", 20),
    rapida("Dos bucles anidados de 20 vueltas cada uno: ¿cuántas veces se ejecuta lo de adentro?", ["400"], segundos=15),
    rapida(QI, "1", "print([5, 8, 2].index(8))", 15),
    rapida("Búsqueda lineal en [4, 8, 1, 8]: ¿cuántas comparaciones hace para encontrar el 8?", ["2", "dos"], segundos=15),
    rapida(QI, "2", "l = [1, 3, 5, 7, 9]\nprint(l[(0 + 4) // 2] // 2)", 25),
    rapida("¿Cuántos intercambios hace burbuja con [2, 1, 3]?", ["1", "uno"], segundos=15),
    rapida(QI, "True", "print(5 in {1, 5, 9})", 12),
    rapida("Partiendo a la mitad, ¿cuántas veces se divide 32 hasta llegar a 1?", ["5", "cinco"], segundos=15),
    rapida(QI, ["[1, 2]", "[1,2]"], "l = [2, 1]\nif l[0] > l[1]:\n    l[0], l[1] = l[1], l[0]\nprint(l)", 20),
]

# ──────────────────────────────────────────────────────────────────────────
# PROYECTOS FINALES DE LA ETAPA 3
# ──────────────────────────────────────────────────────────────────────────
_CLUB_1 = c('''
ana = set(input().split())
leo = set(input().split())
print(f"En común: {sorted(ana & leo)}")
''')
_CLUB_2 = _CLUB_1 + "\n" + c('''
print(f"Solo Ana: {sorted(ana - leo)}")
print(f"Solo Leo: {sorted(leo - ana)}")
''')
_CLUB_3 = _CLUB_2 + "\n" + c('''
todos = ana | leo
print(f"Libros distintos: {len(todos)}")
print(f"Más largo: {max(sorted(todos), key=len)}")
''')
PROYECTO_E11 = proyecto(
    "El club de lectura",
    "Ana y Leo fundaron un club de lectura y quieren comparar los libros que leyeron. Cada uno escribe "
    "sus libros en una línea (una palabra por libro). Vas a usar conjuntos para descubrir qué tienen en "
    "común y qué recomendarse.",
    [
        hito("Libros en común",
             "Pide los libros de Ana (primera línea) y los de Leo (segunda línea). Muestra los que leyeron "
             "LOS DOS, ordenados alfabéticamente:\n\nEn común: ['Matilda', 'Momo']\n\n"
             "(para «Momo Matilda Coraline» y «Matilda Hobbit Momo»)",
             [("Momo Matilda Coraline\nMatilda Hobbit Momo", "En común: ['Matilda', 'Momo']"),
              ("A B\nC", "En común: []")], _CLUB_1, requiere=["set"]),
        hito("Recomendaciones",
             "Agrega los libros que leyó SOLO Ana y SOLO Leo (ordenados), para que se los recomienden:\n\n"
             "En común: ['Matilda', 'Momo']\nSolo Ana: ['Coraline']\nSolo Leo: ['Hobbit']",
             [("Momo Matilda Coraline\nMatilda Hobbit Momo",
               "En común: ['Matilda', 'Momo']\nSolo Ana: ['Coraline']\nSolo Leo: ['Hobbit']"),
              ("A B\nC", "En común: []\nSolo Ana: ['A', 'B']\nSolo Leo: ['C']")], _CLUB_2,
             pista="La diferencia a - b da lo que está en a pero no en b."),
        hito("Estadísticas del club",
             "Agrega cuántos libros DISTINTOS leyeron entre los dos y cuál tiene el nombre más largo (si hay "
             "empate, el primero en orden alfabético):\n\n...\nLibros distintos: 4\nMás largo: Coraline",
             [("Momo Matilda Coraline\nMatilda Hobbit Momo",
               "En común: ['Matilda', 'Momo']\nSolo Ana: ['Coraline']\nSolo Leo: ['Hobbit']\nLibros distintos: 4\nMás largo: Coraline"),
              ("A B\nC", "En común: []\nSolo Ana: ['A', 'B']\nSolo Leo: ['C']\nLibros distintos: 3\nMás largo: A")],
             _CLUB_3, pista="La unión a | b junta todo. max(sorted(todos), key=len) respeta el orden alfabético en empates."),
    ])

_NOTAS_1 = c('''
def promedio(*notas):
    return round(sum(notas) / len(notas), 1)

alumnos = {}
for i in range(int(input())):
    partes = input().split()
    alumnos[partes[0]] = promedio(*[int(x) for x in partes[1:]])
for nombre, prom in alumnos.items():
    print(f"{nombre}: {prom}")
''')
_NOTAS_2 = _NOTAS_1 + "\n" + 'print("Ranking: " + ", ".join(sorted(alumnos, key=lambda n: alumnos[n], reverse=True)))'
_NOTAS_3 = _NOTAS_2 + "\n" + 'print(f"Aprobados: {list(filter(lambda n: alumnos[n] >= 6, alumnos))}")'
PROYECTO_E12 = proyecto(
    "La máquina de calificaciones",
    "El profe quiere un programa que calcule promedios, arme un ranking y diga quién aprobó. Vas a usar "
    "funciones con *args, lambda, sorted y filter.",
    [
        hito("Promedios",
             "Crea la función promedio(*notas) que devuelva el promedio redondeado a 1 decimal. Pide n y n líneas "
             "«nombre nota nota ...» (cada alumno puede tener distinta cantidad de notas) y muestra cada promedio "
             "en el orden de entrada:\n\nAna: 8.0\nLeo: 5.5\nMia: 9.5\n\n(para 3 / Ana 7 9 8 / Leo 5 6 / Mia 10 9)",
             [("3\nAna 7 9 8\nLeo 5 6\nMia 10 9", "Ana: 8.0\nLeo: 5.5\nMia: 9.5"), ("1\nTeo 4", "Teo: 4.0")],
             _NOTAS_1, requiere=["def promedio(*"]),
        hito("El ranking",
             "Agrega una línea con los nombres ordenados de MAYOR a menor promedio (usa sorted con key=lambda):\n\n"
             "...\nRanking: Mia, Ana, Leo",
             [("3\nAna 7 9 8\nLeo 5 6\nMia 10 9", "Ana: 8.0\nLeo: 5.5\nMia: 9.5\nRanking: Mia, Ana, Leo"),
              ("1\nTeo 4", "Teo: 4.0\nRanking: Teo")], _NOTAS_2, requiere=["lambda"]),
        hito("¿Quién aprobó?",
             "Agrega la lista de los que aprobaron (promedio 6 o más), en el orden de entrada, usando filter:\n\n"
             "...\nAprobados: ['Ana', 'Mia']",
             [("3\nAna 7 9 8\nLeo 5 6\nMia 10 9",
               "Ana: 8.0\nLeo: 5.5\nMia: 9.5\nRanking: Mia, Ana, Leo\nAprobados: ['Ana', 'Mia']"),
              ("1\nTeo 4", "Teo: 4.0\nRanking: Teo\nAprobados: []")], _NOTAS_3, requiere=["filter"]),
    ])

_MASCOTA_1 = c('''
class Mascota:
    def __init__(self, nombre):
        self.nombre = nombre
        self.hambre = 5
        self.felicidad = 5

    def __str__(self):
        return f"{self.nombre} · hambre {self.hambre} · felicidad {self.felicidad}"

m = Mascota(input())
print(m)
''')
_MASCOTA_2 = _MASCOTA_1.replace('''
    def __str__(self):''', '''
    def alimentar(self):
        self.hambre = max(0, self.hambre - 2)

    def jugar(self):
        self.felicidad = min(10, self.felicidad + 2)
        self.hambre = min(10, self.hambre + 1)

    def __str__(self):''').replace("m = Mascota(input())\nprint(m)", '''m = Mascota(input())
for accion in input().split():
    if accion == "comer":
        m.alimentar()
    else:
        m.jugar()
print(m)''')
_MASCOTA_3 = _MASCOTA_2.replace('''
    def __str__(self):''', '''
    def estado(self):
        if self.hambre >= 8:
            return "Hambrienta"
        if self.felicidad >= 8 and self.hambre <= 3:
            return "Feliz"
        if self.felicidad <= 3:
            return "Triste"
        return "Bien"

    def __str__(self):''') + '\nprint(f"Estado: {m.estado()}")'
PROYECTO_E13 = proyecto(
    "Mascota virtual",
    "¡Vas a crear tu propia mascota virtual! Será un objeto con hambre y felicidad que cambian según lo "
    "que hagas con ella: darle de comer o jugar.",
    [
        hito("Nace la mascota",
             "Crea la clase Mascota con nombre, hambre = 5 y felicidad = 5, y un __str__ que devuelva:\n\n"
             "Toby · hambre 5 · felicidad 5\n\nPide el nombre, crea la mascota y muéstrala con print.",
             [("Toby", "Toby · hambre 5 · felicidad 5"), ("Pixel", "Pixel · hambre 5 · felicidad 5")],
             _MASCOTA_1, requiere=["class Mascota", "__str__"]),
        hito("Comer y jugar",
             "Agrega los métodos alimentar() (hambre - 2, nunca menos de 0) y jugar() (felicidad + 2, nunca más "
             "de 10, y hambre + 1, nunca más de 10). Después del nombre, pide una línea de acciones (comer o "
             "jugar) y muestra la mascota al final:\n\nToby · hambre 5 · felicidad 9\n\n(para «jugar jugar comer»)",
             [("Toby\njugar jugar comer", "Toby · hambre 5 · felicidad 9"),
              ("Pixel\ncomer comer comer", "Pixel · hambre 0 · felicidad 5")], _MASCOTA_2,
             requiere=["def alimentar", "def jugar"], pista="max(0, ...) y min(10, ...) ponen los límites."),
        hito("¿Cómo se siente?",
             "Agrega un método estado() y muéstralo al final. Revisa en este orden:\n"
             "1) hambre 8 o más → Hambrienta\n2) felicidad 8 o más y hambre 3 o menos → Feliz\n"
             "3) felicidad 3 o menos → Triste\n4) si no → Bien\n\n...\nEstado: Bien",
             [("Toby\njugar jugar comer", "Toby · hambre 5 · felicidad 9\nEstado: Bien"),
              ("Pixel\njugar jugar comer comer", "Pixel · hambre 3 · felicidad 9\nEstado: Feliz"),
              ("Rex\njugar jugar jugar", "Rex · hambre 8 · felicidad 10\nEstado: Hambrienta")],
             _MASCOTA_3, requiere=["def estado"]),
    ])

_ZOO_1 = c('''
class Animal:
    def __init__(self, nombre):
        self.nombre = nombre

    def sonido(self):
        return "..."

class Leon(Animal):
    def sonido(self):
        return "¡Roar!"

class Mono(Animal):
    def sonido(self):
        return "¡Uh uh!"

TIPOS = {"leon": Leon, "mono": Mono}
zoo = []
for i in range(int(input())):
    tipo, nombre = input().split()
    zoo.append(TIPOS[tipo](nombre))
for a in zoo:
    print(f"{a.nombre}: {a.sonido()}")
''')
_ZOO_2 = _ZOO_1.replace('''class Mono(Animal):''', '''class Pinguino(Animal):
    def sonido(self):
        return "¡Cuac!"

    def nadar(self):
        return "nada feliz"

class Mono(Animal):''').replace('''TIPOS = {"leon": Leon, "mono": Mono}''', '''TIPOS = {"leon": Leon, "mono": Mono, "pinguino": Pinguino}''') + "\n" + \
    'print(f"Nadadores: {[a.nombre for a in zoo if isinstance(a, Pinguino)]}")'
_ZOO_3 = c('''
class AnimalDesconocido(Exception):
    pass

''') + "\n" + _ZOO_2.replace('''zoo = []
for i in range(int(input())):
    tipo, nombre = input().split()
    zoo.append(TIPOS[tipo](nombre))''', '''def crear(tipo, nombre):
    if tipo not in TIPOS:
        raise AnimalDesconocido(tipo)
    return TIPOS[tipo](nombre)

zoo = []
for i in range(int(input())):
    tipo, nombre = input().split()
    try:
        zoo.append(crear(tipo, nombre))
    except AnimalDesconocido:
        print(f"No tenemos lugar para un {tipo}")''')
PROYECTO_E14 = proyecto(
    "El zoológico de objetos",
    "La escuela visita un zoológico… ¡hecho de objetos! Vas a usar herencia para crear distintos animales "
    "que comparten una clase padre, polimorfismo para escucharlos a todos y una excepción propia para los "
    "animales que el zoológico no puede recibir.",
    [
        hito("Los primeros animales",
             "Crea la clase Animal(nombre) con sonido() que devuelva «...» y las hijas Leon («¡Roar!») y Mono "
             "(«¡Uh uh!»). Pide n y n líneas «tipo nombre» (leon o mono) y muestra el sonido de cada uno:\n\n"
             "Simba: ¡Roar!\nKiki: ¡Uh uh!",
             [("2\nleon Simba\nmono Kiki", "Simba: ¡Roar!\nKiki: ¡Uh uh!"), ("1\nmono Bo", "Bo: ¡Uh uh!")],
             _ZOO_1, requiere=["class Leon(Animal)", "class Mono(Animal)"]),
        hito("Llegan los pingüinos",
             "Agrega la clase Pinguino(Animal) con sonido «¡Cuac!» y un método extra nadar(). Al final muestra "
             "la lista de los nombres de los pingüinos usando isinstance:\n\nSimba: ¡Roar!\nPingu: ¡Cuac!\n"
             "Nadadores: ['Pingu']",
             [("2\nleon Simba\npinguino Pingu", "Simba: ¡Roar!\nPingu: ¡Cuac!\nNadadores: ['Pingu']"),
              ("1\nmono Bo", "Bo: ¡Uh uh!\nNadadores: []")], _ZOO_2, requiere=["class Pinguino(Animal)", "isinstance"]),
        hito("Animales que no caben",
             "Crea la excepción AnimalDesconocido (hija de Exception) y una función crear(tipo, nombre) que la "
             "lance si el tipo no existe. Al leer cada línea, si se lanza, muestra en ese momento «No tenemos "
             "lugar para un dragon» (con el tipo) y sigue con los demás.\n\n"
             "Ejemplo (2 / dragon Fuego / leon Simba):\nNo tenemos lugar para un dragon\nSimba: ¡Roar!\nNadadores: []",
             [("2\ndragon Fuego\nleon Simba", "No tenemos lugar para un dragon\nSimba: ¡Roar!\nNadadores: []"),
              ("2\npinguino Pingu\nunicornio Lu", "No tenemos lugar para un unicornio\nPingu: ¡Cuac!\nNadadores: ['Pingu']")],
             _ZOO_3, requiere=["class AnimalDesconocido(Exception)", "raise"]),
    ])

_BIBLIO_1 = c('''
codigos = [int(x) for x in input().split()]
buscado = int(input())
pasos = 0
for c in codigos:
    pasos += 1
    if c == buscado:
        break
print(f"Lineal: {pasos} pasos")
''')
_BIBLIO_2 = _BIBLIO_1 + "\n" + c('''
ordenados = codigos[:]
for v in range(len(ordenados)):
    for i in range(len(ordenados) - 1):
        if ordenados[i] > ordenados[i + 1]:
            ordenados[i], ordenados[i + 1] = ordenados[i + 1], ordenados[i]
print(f"Ordenados: {ordenados}")
''')
_BIBLIO_3 = _BIBLIO_2 + "\n" + c('''
izq, der = 0, len(ordenados) - 1
pasos_b = 0
while izq <= der:
    medio = (izq + der) // 2
    pasos_b += 1
    if ordenados[medio] == buscado:
        break
    elif ordenados[medio] < buscado:
        izq = medio + 1
    else:
        der = medio - 1
print(f"Binaria: {pasos_b} pasos")
if pasos_b < pasos:
    print("¡La binaria fue más rápida!")
else:
    print("Esta vez la lineal no perdió")
''')
PROYECTO_E15 = proyecto(
    "El buscador de la biblioteca",
    "La biblioteca guarda los libros con un código numérico, pero están desordenados. Vas a programar el "
    "buscador: primero con búsqueda lineal, después ordenando los códigos con burbuja y, al final, con "
    "búsqueda binaria, para comparar cuántos pasos necesita cada uno. (El código buscado siempre existe.)",
    [
        hito("Búsqueda lineal",
             "Pide los códigos en una línea y después el código buscado. Búscalo con búsqueda lineal y muestra "
             "cuántos pasos (comparaciones) hizo:\n\nLineal: 6 pasos\n\n(para «42 7 19 88 3 61 25 50» y 61)",
             [("42 7 19 88 3 61 25 50\n61", "Lineal: 6 pasos"), ("5 9 1\n5", "Lineal: 1 pasos")], _BIBLIO_1,
             requiere=["for|while"]),
        hito("Ordenar los códigos",
             "Copia la lista (codigos[:]) y ordénala con BURBUJA (sin sorted ni sort). Muéstrala:\n\n"
             "...\nOrdenados: [3, 7, 19, 25, 42, 50, 61, 88]",
             [("42 7 19 88 3 61 25 50\n61", "Lineal: 6 pasos\nOrdenados: [3, 7, 19, 25, 42, 50, 61, 88]"),
              ("5 9 1\n5", "Lineal: 1 pasos\nOrdenados: [1, 5, 9]")], _BIBLIO_2,
             pista="Dos for anidados que intercambian vecinos desordenados."),
        hito("Búsqueda binaria",
             "Busca el código en la lista ORDENADA con búsqueda binaria y muestra sus pasos (cada «medio» "
             "mirado es un paso). Después di cuál ganó: «¡La binaria fue más rápida!» si hizo MENOS pasos; si "
             "no, «Esta vez la lineal no perdió».\n\n...\nBinaria: 3 pasos\n¡La binaria fue más rápida!",
             [("42 7 19 88 3 61 25 50\n61",
               "Lineal: 6 pasos\nOrdenados: [3, 7, 19, 25, 42, 50, 61, 88]\nBinaria: 3 pasos\n¡La binaria fue más rápida!"),
              ("5 9 1\n5", "Lineal: 1 pasos\nOrdenados: [1, 5, 9]\nBinaria: 1 pasos\nEsta vez la lineal no perdió")],
             _BIBLIO_3, requiere=["while"]),
    ])

DESAFIOS += [
    # ── Sección 11 ──────────────────────────────────────────────────────
    desafio("d31", 11, "Letras sin repetir",
            "Pide una palabra y muestra «Todas distintas» si ninguna letra se repite o «Hay repetidas» si "
            "alguna aparece más de una vez (sin importar mayúsculas). Pista: compara con un set.\n\n"
            "Ejemplo: murcielago → Todas distintas · banana → Hay repetidas",
            [("murcielago", "Todas distintas"), ("banana", "Hay repetidas"), ("Ana", "Hay repetidas")],
            'p = input().lower()\nprint("Todas distintas" if len(set(p)) == len(p) else "Hay repetidas")',
            pista="Si len(set(palabra)) == len(palabra), no hay letras repetidas."),
    desafio("d32", 11, "¿Son anagramas?",
            "Dos palabras son ANAGRAMAS si tienen exactamente las mismas letras en otro orden (amor y roma). "
            "Pide dos palabras y muestra «Son anagramas» o «No son anagramas» (sin importar mayúsculas).",
            [("amor\nRoma", "Son anagramas"), ("sol\nlos", "Son anagramas"), ("casa\ncosa", "No son anagramas"),
             ("aab\nabb", "No son anagramas")],
            'a = input().lower()\nb = input().lower()\nprint("Son anagramas" if sorted(a) == sorted(b) else "No son anagramas")',
            pista="sorted(palabra) ordena sus letras: si quedan iguales, son anagramas. (¡Ojo! set no sirve si hay letras repetidas.)"),
    desafio("d33", 11, "Parejas que suman",
            "Pide números en una línea y después un número objetivo. Muestra cuántas PAREJAS de posiciones "
            "distintas suman el objetivo (cada pareja se cuenta una sola vez).\n\nEjemplo: 1 2 3 4 5 y 6 → 2 "
            "(1+5 y 2+4)",
            [("1 2 3 4 5\n6", "2"), ("3 3 3\n6", "3"), ("1 2\n10", "0")],
            'n = [int(x) for x in input().split()]\nobj = int(input())\nc = 0\nfor i in range(len(n)):\n'
            '    for j in range(i + 1, len(n)):\n        if n[i] + n[j] == obj:\n            c += 1\nprint(c)',
            pista="Dos bucles: j empieza en i + 1 para no repetir parejas."),
    # ── Sección 12 ──────────────────────────────────────────────────────
    desafio("d34", 12, "Fibonacci recursivo",
            "La sucesión de Fibonacci empieza 0, 1, 1, 2, 3, 5, 8... (cada número es la suma de los dos "
            "anteriores). Crea una función RECURSIVA fib(n) y muestra el número en la posición n (fib(0) = 0, "
            "fib(1) = 1).\n\nEjemplo: 6 → 8",
            [("6", "8"), ("0", "0"), ("1", "1"), ("10", "55")],
            "def fib(n):\n    if n < 2:\n        return n\n    return fib(n - 1) + fib(n - 2)\n\nprint(fib(int(input())))",
            requiere=["def fib"], pista="fib(n) = fib(n - 1) + fib(n - 2), con casos base fib(0) y fib(1)."),
    desafio("d35", 12, "Ordenar por la última letra",
            "Pide palabras en una línea y muéstralas ordenadas por su ÚLTIMA letra (si empatan, conservan el "
            "orden de entrada), separadas por espacios. Usa sorted con key=lambda.\n\nEjemplo: sol casa luz → casa sol luz",
            [("sol casa luz", "casa sol luz"), ("pez gato ave", "ave gato pez")],
            'print(" ".join(sorted(input().split(), key=lambda p: p[-1])))', requiere=["lambda"]),
    desafio("d36", 12, "El juez de la olimpiada",
            "En una olimpiada se quita la nota MÁS ALTA y la MÁS BAJA y se promedian las demás. Crea "
            "def nota_final(*notas) y pide notas en una línea. Muestra el resultado redondeado a 1 decimal.\n\n"
            "Ejemplo: 7 9 8 10 6 → 8.0",
            [("7 9 8 10 6", "8.0"), ("5 5 5", "5.0"), ("1 9 6 8", "7.0")],
            "def nota_final(*notas):\n    medio = sorted(notas)[1:-1]\n    return round(sum(medio) / len(medio), 1)\n\n"
            "print(nota_final(*map(int, input().split())))", requiere=["def nota_final(*"]),
    # ── Sección 13 ──────────────────────────────────────────────────────
    desafio("d37", 13, "Fracciones simplificadas",
            "Crea la clase Fraccion(num, den) que en __init__ la simplifique dividiendo ambos por math.gcd, y "
            "un __str__ que devuelva «2/3». Pide numerador y denominador y muéstrala.\n\nEjemplo: 4 y 6 → 2/3",
            [("4\n6", "2/3"), ("10\n5", "2/1"), ("3\n7", "3/7")],
            'import math\n\nclass Fraccion:\n    def __init__(self, num, den):\n        g = math.gcd(num, den)\n'
            '        self.num = num // g\n        self.den = den // g\n\n    def __str__(self):\n'
            '        return f"{self.num}/{self.den}"\n\nprint(Fraccion(int(input()), int(input())))',
            inicial="import math\n", requiere=["class Fraccion", "__str__"]),
    desafio("d38", 13, "La pila de platos",
            "Una PILA funciona como una torre de platos: el último que pones es el primero que sacas. Crea la "
            "clase Pila con apilar(x), desapilar() (devuelve el de arriba o «vacía» si no hay) y __len__. Pide "
            "una línea de órdenes como «+3 +5 - +7 -» (+n apila, - desapila) y muestra cada valor desapilado "
            "y al final cuántos quedan:\n\n5\n7\nQuedan: 1",
            [("+3 +5 - +7 -", "5\n7\nQuedan: 1"), ("- +1", "vacía\nQuedan: 1")],
            'class Pila:\n    def __init__(self):\n        self.datos = []\n    def apilar(self, x):\n        self.datos.append(x)\n'
            '    def desapilar(self):\n        return self.datos.pop() if self.datos else "vacía"\n    def __len__(self):\n'
            '        return len(self.datos)\n\np = Pila()\nfor orden in input().split():\n    if orden == "-":\n'
            '        print(p.desapilar())\n    else:\n        p.apilar(int(orden[1:]))\nprint(f"Quedan: {len(p)}")',
            requiere=["class Pila", "__len__"], pista="lista.pop() saca el último elemento."),
    desafio("d39", 13, "El reloj que avanza",
            "Crea la clase Reloj(horas, minutos) con un método avanzar(minutos) (si pasa de 23:59 vuelve a 00:00) "
            "y un __str__ «hh:mm». Pide la hora inicial (horas y minutos) y cuántos minutos avanzar; muestra el "
            "reloj.\n\nEjemplo: 23, 50 y 20 → 00:10",
            [("23\n50\n20", "00:10"), ("8\n5\n0", "08:05"), ("10\n30\n125", "12:35")],
            'class Reloj:\n    def __init__(self, h, m):\n        self.total = h * 60 + m\n    def avanzar(self, minutos):\n'
            '        self.total = (self.total + minutos) % (24 * 60)\n    def __str__(self):\n'
            '        h, m = divmod(self.total, 60)\n        return f"{h:02d}:{m:02d}"\n\n'
            'r = Reloj(int(input()), int(input()))\nr.avanzar(int(input()))\nprint(r)', requiere=["class Reloj", "__str__"],
            pista="Guarda todo en minutos y usa % (24 * 60) para dar la vuelta."),
    # ── Sección 14 ──────────────────────────────────────────────────────
    desafio("d40", 14, "Carrera de vehículos",
            "Crea Vehiculo(nombre) con velocidad() que devuelva 50 y las hijas Bici (20) y Auto (120). Pide una "
            "línea de vehículos como «bici auto bici», crea los objetos (llámalos v1, v2...) y muestra el más "
            "rápido con su velocidad:\n\nGana: v2 (120)",
            [("bici auto bici", "Gana: v2 (120)"), ("bici bici", "Gana: v1 (20)"), ("otro bici", "Gana: v1 (50)")],
            'class Vehiculo:\n    def __init__(self, nombre):\n        self.nombre = nombre\n    def velocidad(self):\n        return 50\n'
            'class Bici(Vehiculo):\n    def velocidad(self):\n        return 20\nclass Auto(Vehiculo):\n    def velocidad(self):\n        return 120\n\n'
            'clases = {"bici": Bici, "auto": Auto}\nvs = [clases.get(t, Vehiculo)(f"v{i + 1}") for i, t in enumerate(input().split())]\n'
            'g = max(vs, key=lambda v: v.velocidad())\nprint(f"Gana: {g.nombre} ({g.velocidad()})")',
            requiere=["class Bici(Vehiculo)", "class Auto(Vehiculo)"],
            pista="Un tipo desconocido es un Vehiculo común (50). Si empatan, gana el primero: max lo hace así."),
    desafio("d41", 14, "Figuras ordenadas",
            "Crea la clase Figura con __lt__ que compare por área, y las hijas Cuadrado(lado) y Circulo(radio) "
            "(área = 3 × radio², para usar enteros), cada una con un __str__ como «cuadrado 9». Pide figuras en "
            "una línea como «cuadrado:3 circulo:2», ordénalas con sorted() (sin key) y muéstralas de menor a "
            "mayor área, una por línea.\n\nEjemplo: cuadrado:3 circulo:2 → debe aparecer:\ncuadrado 9\ncírculo 12",
            [("cuadrado:3 circulo:2", "cuadrado 9\ncírculo 12"), ("circulo:1 cuadrado:1", "cuadrado 1\ncírculo 3")],
            'class Figura:\n    def __lt__(self, otra):\n        return self.area() < otra.area()\n'
            'class Cuadrado(Figura):\n    def __init__(self, l):\n        self.l = l\n    def area(self):\n        return self.l ** 2\n'
            '    def __str__(self):\n        return f"cuadrado {self.area()}"\n'
            'class Circulo(Figura):\n    def __init__(self, r):\n        self.r = r\n    def area(self):\n        return 3 * self.r ** 2\n'
            '    def __str__(self):\n        return f"círculo {self.area()}"\n\nfiguras = []\nfor parte in input().split():\n'
            '    tipo, n = parte.split(":")\n    figuras.append(Cuadrado(int(n)) if tipo == "cuadrado" else Circulo(int(n)))\n'
            'for f in sorted(figuras):\n    print(f)', requiere=["__lt__", "class Cuadrado(Figura)"]),
    desafio("d42", 14, "El validador de contraseñas",
            "Crea la excepción ClaveDebil (hija de Exception) y una función validar(clave) que la lance con un "
            "mensaje si la clave tiene menos de 8 caracteres («muy corta») o si no tiene ningún número («sin "
            "números»). Pide una clave y muestra «Clave segura» o «Clave débil: muy corta».",
            [("hola", "Clave débil: muy corta"), ("superclave", "Clave débil: sin números"), ("python2026", "Clave segura")],
            'class ClaveDebil(Exception):\n    pass\n\ndef validar(clave):\n    if len(clave) < 8:\n        raise ClaveDebil("muy corta")\n'
            '    if not any(c.isdigit() for c in clave):\n        raise ClaveDebil("sin números")\n\ntry:\n    validar(input())\n'
            '    print("Clave segura")\nexcept ClaveDebil as e:\n    print(f"Clave débil: {e}")',
            requiere=["class ClaveDebil(Exception)", "raise"], pista="c.isdigit() dice si un carácter es un número."),
    # ── Sección 15 ──────────────────────────────────────────────────────
    desafio("d43", 15, "Adivina con mitades",
            "Pensé un número del 1 al 100. Tu programa adivina SIEMPRE el del medio del rango que queda "
            "(empezando con (1 + 100) // 2 = 50) y achica el rango según si el número es mayor o menor. Pide el "
            "número secreto y muestra cuántos intentos necesitó.\n\nEjemplo: 50 → 1 · 75 → 2",
            [("50", "1"), ("75", "2"), ("1", "6"), ("100", "7")],
            'secreto = int(input())\nizq, der = 1, 100\nintentos = 0\nwhile True:\n    intento = (izq + der) // 2\n'
            '    intentos += 1\n    if intento == secreto:\n        break\n    elif intento < secreto:\n        izq = intento + 1\n'
            '    else:\n        der = intento - 1\nprint(intentos)', requiere=["while"]),
    desafio("d44", 15, "Ordenar por inserción",
            "El ordenamiento por INSERCIÓN toma cada número y lo «inserta» en su lugar entre los ya ordenados, "
            "como cuando ordenas cartas en la mano. Pide números en una línea, ordénalos así (sin sorted ni sort) "
            "y muestra la lista.\n\nEjemplo: 4 2 5 1 → [1, 2, 4, 5]",
            [("4 2 5 1", "[1, 2, 4, 5]"), ("3 3 1", "[1, 3, 3]"), ("8", "[8]")],
            'l = [int(x) for x in input().split()]\nfor i in range(1, len(l)):\n    actual = l[i]\n    j = i - 1\n'
            '    while j >= 0 and l[j] > actual:\n        l[j + 1] = l[j]\n        j -= 1\n    l[j + 1] = actual\nprint(l)',
            pista="Guarda el número, corre a la derecha los mayores que él y ponlo en el hueco."),
    desafio("d45", 15, "La moda del curso",
            "La MODA es el valor que más se repite. Pide notas en una línea y muestra la moda recorriendo la lista "
            "UNA sola vez con un diccionario (si hay empate, la que apareció primero).\n\nEjemplo: 7 8 7 9 8 7 → 7",
            [("7 8 7 9 8 7", "7"), ("5 6", "5"), ("1 2 2 1", "1")],
            'cuenta = {}\nfor n in input().split():\n    cuenta[n] = cuenta.get(n, 0) + 1\n'
            'moda = max(cuenta, key=lambda n: cuenta[n])\nprint(moda)', pista="Cuenta con un diccionario y busca el mayor conteo."),
]

# ──────────────────────────────────────────────────────────────────────────
# Secciones, etapas y niveles de referencia
# Etapas 1-5: temario PCEP™-30-02 del Python Institute (secciones: 1 Fundamentos,
# 2 Control de flujo, 3 Colecciones, 4 Funciones y excepciones).
# Etapas 6-7: temas de NumPy y pandas del PCED™ (Entry-Level Data Analyst).
# Es una referencia orientativa, no una certificación oficial.
# ──────────────────────────────────────────────────────────────────────────
SECCIONES = [
    {"id": "e1", "numero": 1, "etapa": 1, "titulo": "Despegue", "color": "#5B5BD6",
     "descripcion": "print, números, variables, tipos de datos e input()",
     "lecciones": E1, "examen": EXAMEN_E1, "relampago": RELAMPAGO_E1, "proyecto": PROYECTO_E1,
     "nivel": {"nombre": "Principiante I · Chispa",
               "referencia": "PCEP™ Sección 1: Fundamentos de programación en Python",
               "avance": "25 % del temario PCEP"}},
    {"id": "e2", "numero": 2, "etapa": 1, "titulo": "Decisiones", "color": "#0EA5E9",
     "descripcion": "Comparaciones, if, else, elif, and, or y not",
     "lecciones": E2, "examen": EXAMEN_E2, "relampago": RELAMPAGO_E2, "proyecto": PROYECTO_E2,
     "nivel": {"nombre": "Principiante II · Llama",
               "referencia": "PCEP™ Sección 2: Control de flujo (bloques condicionales)",
               "avance": "40 % del temario PCEP"}},
    {"id": "e3", "numero": 3, "etapa": 1, "titulo": "Bucles", "color": "#23A55A",
     "descripcion": "while, for, range, acumuladores, break y continue",
     "lecciones": E3, "examen": EXAMEN_E3, "relampago": RELAMPAGO_E3, "proyecto": PROYECTO_E3,
     "nivel": {"nombre": "Básico I · Fuego",
               "referencia": "PCEP™ Sección 2: Control de flujo (bucles) — sección completa",
               "avance": "55 % del temario PCEP"}},
    {"id": "e4", "numero": 4, "etapa": 1, "titulo": "Listas y textos", "color": "#FF8A1C",
     "descripcion": "Listas, índices, cadenas, split, join y más",
     "lecciones": E4, "examen": EXAMEN_E4, "relampago": RELAMPAGO_E4, "proyecto": PROYECTO_E4,
     "nivel": {"nombre": "Básico II · Volcán",
               "referencia": "PCEP™ Sección 3: Colecciones de datos (listas y cadenas)",
               "avance": "75 % del temario PCEP"}},
    {"id": "e5", "numero": 5, "etapa": 1, "titulo": "Funciones y diccionarios", "color": "#D946EF",
     "descripcion": "def, parámetros, return, diccionarios y try/except",
     "lecciones": E5, "examen": EXAMEN_E5, "relampago": RELAMPAGO_E5, "proyecto": PROYECTO_E5,
     "nivel": {"nombre": "Nivel de entrada · Estrella",
               "referencia": "PCEP™ Secciones 3 y 4: Diccionarios, funciones y excepciones",
               "avance": "Temario PCEP (nivel de entrada) cubierto"}},
    # Etapas de ciencia de datos: necesitan NumPy y Pandas ("librerias": True).
    {"id": "e6", "numero": 6, "etapa": 2, "titulo": "NumPy: números en masa", "color": "#0D9488",
     "descripcion": "arrays, estadísticas, filtros, arange y tablas 2D", "librerias": True,
     "lecciones": E6, "examen": EXAMEN_E6, "relampago": RELAMPAGO_E6, "proyecto": PROYECTO_E6,
     "nivel": {"nombre": "Analista de datos I · Cometa",
               "referencia": "PCED™ (Python Institute): cálculo numérico con NumPy",
               "avance": "Más allá del PCEP: primeros pasos en ciencia de datos"}},
    {"id": "e7", "numero": 7, "etapa": 2, "titulo": "Pandas: analiza datos", "color": "#E11D48",
     "descripcion": "Series, DataFrames, filtros, ordenar, agrupar y archivos CSV", "librerias": True,
     "lecciones": E7, "examen": EXAMEN_E7, "relampago": RELAMPAGO_E7, "proyecto": PROYECTO_E7,
     "nivel": {"nombre": "Analista de datos II · Galaxia",
               "referencia": "PCED™ (Python Institute): análisis de datos con pandas",
               "avance": "Bases del análisis de datos con Python"}},
    # Módulos de la biblioteca estándar (no hay que instalar nada).
    {"id": "e8", "numero": 8, "etapa": 2, "titulo": "math y random", "color": "#7C3AED",
     "descripcion": "Módulos, import, matemáticas, azar, semillas y simulaciones",
     "lecciones": E8, "examen": EXAMEN_E8, "relampago": RELAMPAGO_E8, "proyecto": PROYECTO_E8,
     "nivel": {"nombre": "Mago del azar", "referencia": "Biblioteca estándar: math y random",
               "avance": "Módulos de Python"}},
    {"id": "e9", "numero": 9, "etapa": 2, "titulo": "time y datetime", "color": "#0891B2",
     "descripcion": "Pausas, cronómetros, fechas, días entre fechas y formatos",
     "lecciones": E9, "examen": EXAMEN_E9, "relampago": RELAMPAGO_E9, "proyecto": PROYECTO_E9,
     "nivel": {"nombre": "Guardián del tiempo", "referencia": "Biblioteca estándar: time y datetime",
               "avance": "Módulos de Python"}},
    {"id": "e10", "numero": 10, "etapa": 2, "titulo": "Archivos y JSON", "color": "#65A30D",
     "descripcion": "Escribir y leer archivos, json, os.path y errores de archivos",
     "lecciones": E10, "examen": EXAMEN_E10, "relampago": RELAMPAGO_E10, "proyecto": PROYECTO_E10,
     "nivel": {"nombre": "Archivista", "referencia": "Biblioteca estándar: open, json y os",
               "avance": "Módulos de Python"}},
    # Etapa 3: programación orientada a objetos, funciones avanzadas y algoritmos (temas del PCAP™).
    {"id": "e11", "numero": 11, "etapa": 3, "titulo": "Tuplas, conjuntos y comprensiones", "color": "#DB2777",
     "descripcion": "tuple, set, unión e intersección, comprensiones, zip y enumerate",
     "lecciones": E11, "examen": EXAMEN_E11, "relampago": RELAMPAGO_E11, "proyecto": PROYECTO_E11,
     "nivel": {"nombre": "Coleccionista", "referencia": "PCAP™: colecciones y comprensiones", "avance": "Etapa 3"}},
    {"id": "e12", "numero": 12, "etapa": 3, "titulo": "Funciones poderosas", "color": "#EA580C",
     "descripcion": "Valores por defecto, *args, lambda, sorted con key, map, filter y recursión",
     "lecciones": E12, "examen": EXAMEN_E12, "relampago": RELAMPAGO_E12, "proyecto": PROYECTO_E12,
     "nivel": {"nombre": "Hechicero de funciones", "referencia": "PCAP™: funciones avanzadas", "avance": "Etapa 3"}},
    {"id": "e13", "numero": 13, "etapa": 3, "titulo": "Clases y objetos", "color": "#2563EB",
     "descripcion": "class, __init__, self, métodos, __str__ y listas de objetos",
     "lecciones": E13, "examen": EXAMEN_E13, "relampago": RELAMPAGO_E13, "proyecto": PROYECTO_E13,
     "nivel": {"nombre": "Arquitecto de objetos", "referencia": "PCAP™: programación orientada a objetos",
               "avance": "Etapa 3"}},
    {"id": "e14", "numero": 14, "etapa": 3, "titulo": "Herencia y más POO", "color": "#9333EA",
     "descripcion": "Herencia, super(), polimorfismo, métodos especiales y excepciones propias",
     "lecciones": E14, "examen": EXAMEN_E14, "relampago": RELAMPAGO_E14, "proyecto": PROYECTO_E14,
     "nivel": {"nombre": "Maestro de la herencia", "referencia": "PCAP™: herencia y excepciones",
               "avance": "Etapa 3"}},
    {"id": "e15", "numero": 15, "etapa": 3, "titulo": "Algoritmos: buscar y ordenar", "color": "#059669",
     "descripcion": "Búsqueda lineal y binaria, burbuja, selección y eficiencia",
     "lecciones": E15, "examen": EXAMEN_E15, "relampago": RELAMPAGO_E15, "proyecto": PROYECTO_E15,
     "nivel": {"nombre": "Algoritmista", "referencia": "Algoritmos clásicos de búsqueda y ordenamiento",
               "avance": "Etapa 3"}},
]

# Las SECCIONES se agrupan en 4 ETAPAS. Cada etapa completa (todos sus proyectos
# finales aprobados) entrega un DIPLOMA.
ETAPAS = [
    {"id": "E1", "numero": 1, "titulo": "Fundamentos de Python", "color": "#5B5BD6",
     "descripcion": "Secciones 1 a 5: de print hasta funciones, diccionarios y errores",
     "secciones": ["e1", "e2", "e3", "e4", "e5"],
     "nivel": {"nombre": "Programador/a Python · Nivel de entrada",
               "referencia": "Temario completo del PCEP™ (Python Institute)",
               "avance": "Etapa 1 de 4"}},
    {"id": "E2", "numero": 2, "titulo": "Python para datos y módulos", "color": "#0D9488",
     "descripcion": "Secciones 6 a 10: NumPy, Pandas, math, random, time, datetime, archivos y JSON",
     "secciones": ["e6", "e7", "e8", "e9", "e10"],
     "nivel": {"nombre": "Analista de datos Python · Nivel de entrada",
               "referencia": "NumPy y pandas del PCED™ (Python Institute) + biblioteca estándar",
               "avance": "Etapa 2 de 4"}},
    {"id": "E3", "numero": 3, "titulo": "Python avanzado: objetos y algoritmos", "color": "#BE185D",
     "descripcion": "Secciones 11 a 15: colecciones, funciones avanzadas, clases, herencia y algoritmos",
     "secciones": ["e11", "e12", "e13", "e14", "e15"],
     "nivel": {"nombre": "Programador/a Python · Nivel asociado",
               "referencia": "Temas del PCAP™ (Python Institute): POO, funciones avanzadas y colecciones",
               "avance": "Etapa 3 de 4"}},
    {"id": "E4", "numero": 4, "titulo": "Python profesional: estructuras y algoritmos", "color": "#B45309",
     "descripcion": "Secciones 16 a 20: collections, expresiones regulares, generadores, recursión y grafos",
     "secciones": ["e16", "e17", "e18", "e19", "e20"],
     "nivel": {"nombre": "Programador/a Python · Nivel profesional inicial",
               "referencia": "Temas del PCPP1™ (Python Institute) y algoritmos de olimpiadas de informática",
               "avance": "Etapa 4 de 4"}},
]

# Etapa 4 (secciones 16 a 20): en módulos aparte para no agrandar más este archivo.
from .contenido_e4a import DESAFIOS_A, SECCIONES_A  # noqa: E402
from .contenido_e4b import DESAFIOS_B, SECCIONES_B  # noqa: E402

SECCIONES += SECCIONES_A + SECCIONES_B
DESAFIOS += DESAFIOS_A + DESAFIOS_B

# Ejercicios de dibujo con la tortuga dentro de algunas lecciones (van al final de la lección).
DIBUJOS_EN_LECCIONES = {
    "e3l2": dibujo("Dibuja un hexágono regular de lado 60 girando a la izquierda. Usa un for.",
                   "for i in range(6):\n    t.forward(60)\n    t.left(60)",
                   pista="Seis lados: en total la tortuga gira 360 grados, 60 en cada esquina."),
    "e3l5": dibujo("Dibuja 3 cuadrados de lado 40, 80 y 120 que empiecen todos en (0, 0), girando a la izquierda. "
                   "Usa un for dentro de otro.",
                   "for lado in [40, 80, 120]:\n    for i in range(4):\n        t.forward(lado)\n        t.left(90)",
                   pista="El for de afuera elige el lado; el de adentro dibuja los 4 lados de ese cuadrado."),
    "e5l2": dibujo("Crea una función poligono(n, lado) que dibuje un polígono regular girando a la izquierda. Con ella "
                   "dibuja, desde el mismo punto, un triángulo de lado 100 y un pentágono de lado 60.",
                   "def poligono(n, lado):\n    for i in range(n):\n        t.forward(lado)\n        t.left(360 / n)\n\n"
                   "poligono(3, 100)\npoligono(5, 60)",
                   pista="Cada giro es 360 / n. Al terminar un polígono, la tortuga vuelve al punto de partida."),
    "e12l5": dibujo("Espiral recursiva: crea espiral(largo). Si largo > 150 no hace nada; si no, avanza largo, gira 90 "
                    "a la izquierda y llama a espiral(largo + 10). Empieza con espiral(10).",
                    "def espiral(largo):\n    if largo > 150:\n        return\n    t.forward(largo)\n    t.left(90)\n"
                    "    espiral(largo + 10)\n\nespiral(10)",
                    pista="El caso base es largo > 150. La llamada recursiva va al final, con 10 más."),
}
for _sec in SECCIONES:
    for _lec in _sec["lecciones"]:
        if _lec["id"] in DIBUJOS_EN_LECCIONES:
            _lec["pasos"].append(DIBUJOS_EN_LECCIONES[_lec["id"]])


def secciones_de(etapa):
    return [s for s in SECCIONES if s["id"] in etapa["secciones"]]


def etapa_de_seccion(seccion):
    return next(e for e in ETAPAS if seccion["id"] in e["secciones"])



TODAS_LECCIONES = [l for e in SECCIONES for l in e["lecciones"]]


def buscar_leccion(id_):
    for etapa in SECCIONES:
        for i, lec in enumerate(etapa["lecciones"]):
            if lec["id"] == id_:
                return etapa, i, lec
    raise KeyError(id_)
