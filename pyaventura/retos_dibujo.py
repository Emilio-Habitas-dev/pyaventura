"""Retos del Estudio de dibujo. La tortuga empieza en (0, 0) mirando a la derecha
(0 grados) con la pluma abajo. Un reto se supera si la FORMA del dibujo coincide
con la de la solución (los colores son libres)."""
from .contenido import c

INICIAL = "import turtle\n\nt = turtle.Turtle()\n"


def reto(id_, titulo, enunciado, solucion, entradas=("",), pista=""):
    return {"id": id_, "titulo": titulo, "enunciado": enunciado, "solucion": solucion,
            "entradas": list(entradas), "pista": pista, "inicial": INICIAL}


RETOS = [
    reto("cuadrado", "Cuadrado", "Dibuja un cuadrado de lado 100 girando a la IZQUIERDA. Usa un bucle for.",
         INICIAL + "for i in range(4):\n    t.forward(100)\n    t.left(90)",
         pista="Cada lado: forward(100) y left(90). Se repite 4 veces."),
    reto("triangulo", "Triángulo", "Dibuja un triángulo equilátero de lado 120 girando a la izquierda.",
         INICIAL + "for i in range(3):\n    t.forward(120)\n    t.left(120)",
         pista="El giro es lo que le falta al ángulo interior (60) para llegar a 180: 120 grados."),
    reto("escalera", "Escalera", "Dibuja 5 escalones subiendo hacia la derecha. Cada escalón: sube 30 y después "
         "avanza 30 hacia la derecha.",
         INICIAL + "for i in range(5):\n    t.left(90)\n    t.forward(30)\n    t.right(90)\n    t.forward(30)",
         pista="Para subir, gira a la izquierda; para volver a mirar a la derecha, gira a la derecha."),
    reto("estrella", "Estrella", "Dibuja una estrella de 5 puntas: 5 veces avanza 150 y gira 144 grados a la DERECHA.",
         INICIAL + "for i in range(5):\n    t.forward(150)\n    t.right(144)",
         pista="5 × 144 = 720: la tortuga da dos vueltas completas y vuelve al inicio."),
    reto("poligono", "Polígono a pedido", "Pide el número de lados n y el largo de cada lado (en ese orden) y dibuja "
         "el polígono regular girando a la izquierda.",
         INICIAL + "n = int(input())\nlado = int(input())\nfor i in range(n):\n    t.forward(lado)\n    t.left(360 / n)",
         entradas=("6\n50", "8\n40", "3\n100"), pista="Al terminar, la tortuga giró 360 grados en total: cada giro es 360 / n."),
    reto("espiral", "Espiral cuadrada", "Dibuja 20 líneas girando 90 a la izquierda. La primera mide 10 y cada una "
         "mide 10 más que la anterior.",
         INICIAL + "for i in range(1, 21):\n    t.forward(10 * i)\n    t.left(90)",
         pista="El largo depende de la vuelta: 10 * i."),
    reto("casa", "Casa", "Dibuja un cuadrado de lado 100 con la esquina inferior izquierda en (0, 0) y, encima, un "
         "techo: un triángulo equilátero de lado 100 apoyado en el lado de arriba.",
         INICIAL + c('''
         for i in range(4):
             t.forward(100)
             t.left(90)
         t.penup()
         t.goto(0, 100)
         t.pendown()
         t.setheading(60)
         t.forward(100)
         t.right(120)
         t.forward(100)
         '''), pista="Después del cuadrado, ve a (0, 100) con la pluma arriba y empieza el techo mirando a 60 grados."),
    reto("flor", "Flor", "Dibuja 6 círculos de radio 50: después de cada círculo gira 60 grados a la izquierda.",
         INICIAL + "for i in range(6):\n    t.circle(50)\n    t.left(60)",
         pista="t.circle(50) dibuja un círculo completo y deja a la tortuga donde empezó."),
    reto("cuadricula", "Cuadrícula", "Dibuja una cuadrícula de 4 × 4 casillas de lado 25 que ocupe de (0, 0) a "
         "(100, 100).",
         INICIAL + c('''
         t.penup()
         for i in range(5):
             t.goto(0, i * 25)
             t.pendown()
             t.goto(100, i * 25)
             t.penup()
             t.goto(i * 25, 0)
             t.pendown()
             t.goto(i * 25, 100)
             t.penup()
         '''), pista="Son 5 líneas horizontales y 5 verticales, separadas 25. goto con la pluma arriba mueve sin dibujar."),
    reto("arbol", "Árbol fractal", "Crea una función RECURSIVA rama(largo): si largo < 10, no hace nada. Si no: avanza "
         "largo, gira 30 a la izquierda, dibuja rama(largo * 0.7), gira 60 a la derecha, dibuja rama(largo * 0.7), "
         "gira 30 a la izquierda y retrocede largo. Empieza mirando hacia arriba (setheading(90)) con rama(60).",
         INICIAL + c('''
         def rama(largo):
             if largo < 10:
                 return
             t.forward(largo)
             t.left(30)
             rama(largo * 0.7)
             t.right(60)
             rama(largo * 0.7)
             t.left(30)
             t.backward(largo)

         t.setheading(90)
         rama(60)
         '''), pista="Al final de rama la tortuga debe volver a donde empezó y mirando igual: así cada rama no desarma a las demás."),
]

# ── Órdenes de la tortuga: (cómo se escribe, qué hace, ejemplo para la guía) ──
ORDENES = {
    "repetir": ("for i in range(n):", "repite las órdenes de adentro n veces",
                "for i in range(6):\n    t.forward(60)\n    t.left(60)"),
    "forward": ("t.forward(d)", "avanza d pasos dibujando", "t.forward(120)"),
    "backward": ("t.backward(d)", "retrocede d pasos", "t.backward(120)"),
    "left": ("t.left(g)", "gira g grados a la izquierda (sin moverse)", "t.forward(80)\nt.left(90)\nt.forward(80)"),
    "right": ("t.right(g)", "gira g grados a la derecha (sin moverse)", "t.forward(80)\nt.right(90)\nt.forward(80)"),
    "penup": ("t.penup()", "levanta el lápiz: se mueve sin dibujar",
              "for i in range(6):\n    t.forward(15)\n    t.penup()\n    t.forward(10)\n    t.pendown()"),
    "pendown": ("t.pendown()", "baja el lápiz: vuelve a dibujar",
                "t.penup()\nt.forward(60)\nt.pendown()\nt.forward(60)"),
    "goto": ("t.goto(x, y)", "va directo al punto (x, y)", "t.goto(100, 0)\nt.goto(50, 80)\nt.goto(0, 0)"),
    "setheading": ("t.setheading(g)", "mira hacia un ángulo: 0 derecha, 90 arriba, 180 izquierda",
                   "t.setheading(90)\nt.forward(80)\nt.setheading(0)\nt.forward(80)"),
    "circle": ("t.circle(r)", "círculo de radio r (el centro queda a su izquierda)", "t.circle(60)"),
    "color": ('t.color("red")', "color de la línea (en inglés: red, blue, green…)",
              't.color("red")\nt.forward(80)\nt.color("blue")\nt.left(90)\nt.forward(80)'),
    "pensize": ("t.pensize(n)", "grosor de la línea", "t.pensize(8)\nt.forward(120)"),
    "relleno": ("t.begin_fill() … t.end_fill()", "rellena la figura dibujada entre las dos órdenes",
                't.color("black", "gold")\nt.begin_fill()\nfor i in range(4):\n    t.forward(80)\n    t.left(90)\nt.end_fill()'),
    "dot": ('t.dot(d, "color")', "un punto redondo de d de diámetro", 't.dot(60, "orange")'),
    "input": ("int(input())", "lee un número que escribe la persona", None),
    "funcion": ("def nombre(dato):", "crea una función; puede llamarse a sí misma", None),
}
for _r, _ordenes in zip(RETOS, (
        ["repetir", "forward", "left"],                       # cuadrado
        ["repetir", "forward", "left"],                       # triángulo
        ["repetir", "forward", "left", "right"],              # escalera
        ["repetir", "forward", "right"],                      # estrella
        ["input", "repetir", "forward", "left"],              # polígono
        ["repetir", "forward", "left"],                       # espiral
        ["forward", "left", "right", "penup", "goto", "pendown", "setheading"],   # casa
        ["repetir", "circle", "left"],                        # flor
        ["repetir", "penup", "goto", "pendown"],              # cuadrícula
        ["funcion", "forward", "backward", "left", "right", "setheading"])):     # árbol
    _r["ordenes"] = _ordenes
TODAS_LAS_ORDENES = [k for k, v in ORDENES.items() if v[2]]

# Ejemplo completo de la guía: combina varias órdenes.
EJEMPLO_GUIA = {"titulo": "Casa con sol", "codigo": c('''
    t.color("black", "lightblue")    # paredes
    t.begin_fill()
    for i in range(4):
        t.forward(100)
        t.left(90)
    t.end_fill()
    t.color("black", "tomato")       # techo
    t.begin_fill()
    t.goto(0, 100)
    t.goto(50, 160)
    t.goto(100, 100)
    t.goto(0, 100)
    t.end_fill()
    t.penup()                        # puerta
    t.goto(38, 0)
    t.pendown()
    t.color("saddlebrown")
    t.pensize(3)
    t.setheading(90)
    t.forward(45)
    t.right(90)
    t.forward(24)
    t.right(90)
    t.forward(45)
    t.penup()                        # sol
    t.goto(180, 150)
    t.dot(50, "gold")
    ''')}
