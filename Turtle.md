# Turtle: guía para dominarlo antes de la demo

Objetivo: que puedas dibujar en vivo lo que te pidan, explicar por qué funciona y contar cómo lo
corrige PyAventura. Practica todo en **Dibujo → Lienzo libre**.

---

## 1. La idea en una frase

Una **tortuga con un lápiz** empieza en el centro de la pantalla. Tú le das órdenes (avanza, gira,
levanta el lápiz…) y ella dibuja por donde pasa.

```python
import turtle
t = turtle.Turtle()    # tu tortuga se llama t; todas las órdenes empiezan con t.
```

### El plano
- Empieza en **(0, 0)**, el centro, **mirando a la derecha**, con el lápiz **abajo** (dibujando).
- **x** crece hacia la derecha; **y** crece hacia **arriba** (como en matemáticas, no como en
  una pantalla).
- Los ángulos de dirección son: **0° → derecha · 90° → arriba · 180° → izquierda · 270° → abajo**.

```
            y
            ↑   90°
            |
 180° ←-----+-----→ x   0°
            |
            ↓   270°
```

---

## 2. Las órdenes

### Moverse y girar
| Orden | Qué hace | Dibuja |
|---|---|---|
| `t.forward(d)` | avanza `d` pasos en la dirección en que mira | sí |
| `t.backward(d)` | retrocede `d` pasos | sí |
| `t.left(g)` | gira `g` grados a la izquierda (sin moverse) | no |
| `t.right(g)` | gira `g` grados a la derecha (sin moverse) | no |
| `t.goto(x, y)` | va directo al punto (x, y) | sí, si el lápiz está abajo |
| `t.setheading(g)` | mira exactamente hacia el ángulo `g` (90 = arriba) | no |
| `t.home()` | vuelve a (0, 0) mirando a la derecha | sí |

### El lápiz
| Orden | Qué hace |
|---|---|
| `t.penup()` | levanta el lápiz: se mueve **sin** dibujar |
| `t.pendown()` | baja el lápiz: vuelve a dibujar |
| `t.pensize(3)` | grosor de la línea |
| `t.color("red")` | color de la línea (en inglés: red, blue, green, orange, purple, black…) |
| `t.color("black", "yellow")` | borde negro y relleno amarillo |

### Figuras listas
| Orden | Qué hace |
|---|---|
| `t.circle(r)` | círculo de radio `r`; el centro queda a la **izquierda** de la tortuga |
| `t.circle(r, 180)` | medio círculo (un arco de 180°) |
| `t.dot(15)` | un punto de 15 de diámetro |
| `t.write("Hola")` | escribe un texto donde está la tortuga |

### Rellenar
```python
t.begin_fill()
# ... dibuja una figura cerrada ...
t.end_fill()       # aquí se pinta el interior
```

### Abreviaturas que también funcionan
`fd` = forward, `bk` = backward, `lt` = left, `rt` = right, `pu` = penup, `pd` = pendown.

---

## 3. La regla de oro: **gira 360 ÷ número de lados**

Para cerrar una figura, la tortuga da **una vuelta completa: 360°**. En un polígono regular cada
esquina gira lo mismo, así que cada giro mide **360 / n**.

| Figura | n | Giro (360 / n) | Ángulo interior |
|---|---|---|---|
| Triángulo | 3 | **120** | 60 |
| Cuadrado | 4 | **90** | 90 |
| Pentágono | 5 | **72** | 108 |
| Hexágono | 6 | **60** | 120 |
| Octágono | 8 | **45** | 135 |

**Error clásico:** en el triángulo, girar 60 (el ángulo de adentro) en vez de 120. La tortuga gira
lo que **le falta** al ángulo interior para llegar a 180: 180 − 60 = 120.

### El molde para cualquier polígono
```python
n = 6          # número de lados
lado = 80
for i in range(n):
    t.forward(lado)
    t.left(360 / n)
```

---

## 4. Recetario: lo que te pueden pedir

### Cuadrado
```python
for i in range(4):
    t.forward(100)
    t.left(90)
```

### Triángulo equilátero
```python
for i in range(3):
    t.forward(120)
    t.left(120)
```

### Estrella de 5 puntas
```python
for i in range(5):
    t.forward(150)
    t.right(144)
```
**Por qué 144:** la estrella da **dos vueltas** antes de cerrarse: 2 × 360 = 720, y 720 / 5 = 144.
(Regla para estrellas de n puntas impar: girar 180 − 180/n. Con 5: 180 − 36 = 144.)

### Círculo y círculo relleno
```python
t.color("black", "orange")
t.begin_fill()
t.circle(60)
t.end_fill()
```

### Cuadrado relleno de color
```python
t.color("blue", "lightblue")
t.begin_fill()
for i in range(4):
    t.forward(100)
    t.left(90)
t.end_fill()
```

### Espiral cuadrada
```python
for i in range(1, 25):
    t.forward(i * 8)    # cada línea es más larga
    t.left(90)
```

### Flor (repetir y girar)
```python
for i in range(12):
    t.circle(60)
    t.left(30)          # 12 × 30 = 360: una vuelta completa
```

### Flor de cuadrados
```python
for i in range(36):
    for j in range(4):
        t.forward(80)
        t.left(90)
    t.left(10)          # 36 × 10 = 360
```

### Casa (cuadrado + techo)
```python
for i in range(4):          # paredes
    t.forward(100)
    t.left(90)
t.penup()
t.goto(0, 100)              # esquina de arriba a la izquierda
t.pendown()
t.setheading(60)            # el techo sube a 60°
t.forward(100)
t.right(120)
t.forward(100)
```

### Dos figuras separadas (moverse sin dibujar)
```python
for i in range(4):
    t.forward(50)
    t.left(90)
t.penup()
t.goto(100, 0)              # salta a otro lugar sin dibujar
t.pendown()
t.circle(25)
```

### Polígono que pide los datos (input + turtle)
```python
n = int(input())
lado = int(input())
for i in range(n):
    t.forward(lado)
    t.left(360 / n)
```

### Con una función (reutilizar)
```python
def poligono(n, lado):
    for i in range(n):
        t.forward(lado)
        t.left(360 / n)

poligono(3, 100)
poligono(6, 60)
```

### Árbol fractal (recursión, nivel avanzado)
```python
def rama(largo):
    if largo < 10:          # caso base: ramas muy cortas no se dibujan
        return
    t.forward(largo)
    t.left(30)
    rama(largo * 0.7)       # rama izquierda, más corta
    t.right(60)
    rama(largo * 0.7)       # rama derecha
    t.left(30)
    t.backward(largo)       # vuelve a donde empezó

t.setheading(90)            # mirando hacia arriba
rama(60)
```
La clave: cada `rama` **vuelve al punto y a la dirección donde empezó**, así no desarma las demás.

---

## 5. Cómo pensar cuando no sabes hacer algo

1. **¿Cuántos lados o repeticiones hay?** Eso da el `range(...)`.
2. **¿Cuánto gira en cada esquina?** Usa 360 / n, o la vuelta total entre las repeticiones.
3. **¿Algo cambia en cada vuelta?** Si cada línea es más larga, usa la variable del bucle
   (`i * 10`).
4. **¿Hay partes separadas?** Usa `penup()`, `goto()` y `pendown()`.
5. **¿Se repite una figura completa?** Haz una función o un `for` dentro de otro.

Piensa en voz alta: «son 6 lados, entonces giro 360 entre 6, que es 60…». Al jurado le importa
más ver que razonas que verte recitar.

---

## 6. Cómo funciona turtle por dentro en PyAventura

- **El `turtle` normal** de Python abre su propia ventana. En un colegio eso confunde y en algunas
  computadoras falla.
- **PyAventura trae su propia versión** (`pyaventura/tortuga.py`): un módulo «turtle» falso que no
  abre ventanas. Cada vez que la tortuga se mueve con el lápiz abajo, **anota la línea** (desde
  dónde, hasta dónde, color y grosor).
- **El programa del estudiante corre aparte** (en otro proceso), y al terminar le pasa a la app la
  lista de trazos.
- **La app los dibuja animados** en un lienzo (`Canvas`) de Tkinter (`pyaventura/ui/dibujo.py`).
- **Para corregir, compara la forma, no el código:** convierte el dibujo del estudiante y el de la
  solución en una cuadrícula de puntos (**rasterizar**) y mide cuánto se superponen. Con **92 % o
  más** se aprueba. Por eso un cuadrado hecho con `goto` vale igual que uno hecho con `forward`.
- **Si no coincide**, muestra la figura objetivo en gris y el porcentaje de parecido
  («Se parece en un 28 %»).

**Para decir en 15 segundos:**
> «Hicimos nuestra propia tortuga: no abre ventanas, anota los trazos y la app los dibuja. Para
> corregir no compara el código, compara la forma del dibujo: así se acepta cualquier manera
> correcta de hacerlo.»

---

## 7. Práctica para los próximos días

Hazlo en **Lienzo libre**, primero mirando y después **sin mirar**:

- [ ] Cuadrado, triángulo y hexágono con el molde 360/n
- [ ] Estrella de 5 puntas (explica el 144)
- [ ] Cuadrado relleno de color
- [ ] Espiral cuadrada
- [ ] Flor de círculos
- [ ] Dos figuras separadas con penup/goto
- [ ] Polígono con `input()`
- [ ] Los 10 retos del Estudio de dibujo con «¡Figura correcta!»

**Prueba final:** pídele a alguien que te diga una figura (por ejemplo, «un octágono verde
relleno») y dibújala en menos de 2 minutos explicando lo que haces.
