# Python esencial: lo que tienes que dominar para la demo

Si el jurado te pide «programa algo en vivo», casi siempre será algo de este documento. Practica
cada ejercicio en la **Zona libre** de PyAventura y usa **Paso a paso** para ver cómo funciona.

---

## 1. Lo básico en 10 ideas

### 1) Mostrar en pantalla: `print`
```python
print("Hola")              # texto entre comillas
print(3 + 4)               # muestra 7
print("Total:", 15)        # varios valores separados por coma → Total: 15
```

### 2) Variables: cajas con nombre
```python
edad = 12
nombre = "Ana"
edad = edad + 1            # primero calcula la derecha (13) y lo guarda en edad
```
`=` **guarda**; `==` **compara**.

### 3) Tipos de datos
| Tipo | Ejemplo | Qué es |
|---|---|---|
| `int` | `7` | número entero |
| `float` | `3.5` | número con decimales |
| `str` | `"hola"` | texto |
| `bool` | `True` / `False` | verdadero o falso |
| `list` | `[1, 2, 3]` | lista de valores |
| `dict` | `{"Ana": 12}` | pares clave → valor |

### 4) Operaciones
| Símbolo | Qué hace | Ejemplo |
|---|---|---|
| `+ - * /` | suma, resta, multiplica, divide | `7 / 2` → `3.5` |
| `//` | división **entera** | `7 // 2` → `3` |
| `%` | **resto** de la división | `7 % 2` → `1` |
| `**` | potencia | `2 ** 3` → `8` |

**Trucos que salen siempre:**
- `n % 2 == 0` → n es **par**.
- `n % 10` → el último dígito; `n // 10` → quita el último dígito.
- `segundos // 60` → minutos completos; `segundos % 60` → segundos que sobran.

### 5) Pedir datos: `input`
```python
nombre = input()              # SIEMPRE devuelve texto
edad = int(input())           # para números: convertir con int()
```
Error típico: `input() + 1` falla, porque es texto + número.

### 6) Decisiones: `if / elif / else`
```python
if nota >= 90:
    print("A")
elif nota >= 60:      # solo se revisa si lo de arriba fue False
    print("Aprobado")
else:
    print("Reprobado")
```
- Los **dos puntos** `:` y la **sangría** (4 espacios) son obligatorios.
- `and` → las dos condiciones; `or` → al menos una; `not` → lo contrario.

### 7) Repetir: `for` y `while`
```python
for i in range(5):        # i = 0, 1, 2, 3, 4  (el 5 NO entra)
    print(i)

for i in range(1, 11, 2): # 1, 3, 5, 7, 9   (inicio, fin, paso)
    print(i)

n = 3
while n > 0:              # repite MIENTRAS la condición sea True
    print(n)
    n = n - 1
```
- `break` sale del bucle; `continue` salta a la siguiente vuelta.
- **Acumulador:** `total = 0` **antes** del bucle y `total += x` dentro.
- **Contador:** `c = 0` antes y `c += 1` cuando algo se cumple.

### 8) Listas
```python
nums = [4, 8, 15]
nums[0]          # 4  (los índices empiezan en 0)
nums[-1]         # 15 (el último)
nums.append(16)  # agrega al final
len(nums)        # cuántos hay
sum(nums), max(nums), min(nums), sorted(nums)
nums[::-1]       # la lista al revés
for x in nums:   # recorrerla
    print(x)
```

### 9) Textos
```python
s = "Python"
s[0]             # "P"
s[0:3]           # "Pyt"  (el fin no se incluye)
s.upper(), s.lower()
"hola mundo".split()        # ["hola", "mundo"]
"-".join(["a", "b"])        # "a-b"
"a" in "casa"               # True
s[::-1]                     # "nohtyP"
```

### 10) Funciones y diccionarios
```python
def area(base, altura):     # def crea la función
    return base * altura    # return DEVUELVE el resultado

print(area(3, 4))           # 12

edades = {"Ana": 12, "Leo": 11}
edades["Ana"]               # 12
edades["Mia"] = 13          # agrega una clave
for nombre, edad in edades.items():
    print(nombre, edad)
```

---

## 2. Ejercicios que te pueden pedir en vivo (con solución)

> Antes de escribir, **di en voz alta el plan**: «Pido el número, reviso si el resto entre 2 es 0
> y muestro Par o Impar». El jurado evalúa cómo piensas.

### Nivel 1

**Par o impar**
```python
n = int(input())
if n % 2 == 0:
    print("Par")
else:
    print("Impar")
```

**El mayor de tres números (sin max)**
```python
a = int(input())
b = int(input())
c = int(input())
mayor = a
if b > mayor:
    mayor = b
if c > mayor:
    mayor = c
print(mayor)
```

**Tabla de multiplicar**
```python
n = int(input())
for i in range(1, 11):
    print(f"{n} x {i} = {n * i}")
```
`f"..."` es una **f-string**: lo que va entre `{}` se reemplaza por su valor.

**Suma del 1 al n**
```python
n = int(input())
total = 0
for i in range(1, n + 1):   # n + 1 para que n entre
    total += i
print(total)
```

### Nivel 2

**Factorial (5! = 1 × 2 × 3 × 4 × 5 = 120)**
```python
n = int(input())
f = 1                        # empieza en 1, no en 0 (multiplicar por 0 da 0)
for i in range(1, n + 1):
    f *= i
print(f)
```

**Contar vocales**
```python
frase = input().lower()
c = 0
for letra in frase:
    if letra in "aeiouáéíóú":
        c += 1
print(c)
```

**¿Es palíndromo? (oso, radar)**
```python
p = input().lower()
if p == p[::-1]:
    print("Sí")
else:
    print("No")
```

**Promedio de una lista de notas**
```python
notas = [int(x) for x in input().split()]   # "7 9 8" → [7, 9, 8]
print(round(sum(notas) / len(notas), 1))
```

**Convertir segundos a minutos y segundos**
```python
s = int(input())
print(f"{s // 60} min {s % 60} s")      # 130 → 2 min 10 s
```

### Nivel 3

**FizzBuzz** (múltiplo de 3 → Fizz, de 5 → Buzz, de los dos → FizzBuzz)
```python
n = int(input())
for i in range(1, n + 1):
    if i % 15 == 0:          # PRIMERO el caso de los dos
        print("FizzBuzz")
    elif i % 3 == 0:
        print("Fizz")
    elif i % 5 == 0:
        print("Buzz")
    else:
        print(i)
```

**¿Es primo?**
```python
n = int(input())
primo = n > 1
for d in range(2, n):
    if n % d == 0:
        primo = False
        break
print("Primo" if primo else "No primo")
```

**Contar palabras repetidas (diccionario)**
```python
cuenta = {}
for palabra in input().lower().split():
    cuenta[palabra] = cuenta.get(palabra, 0) + 1
print(cuenta)
```
`get(clave, 0)` devuelve 0 si la palabra todavía no está.

**Función que devuelve el mayor de una lista**
```python
def mayor(lista):
    m = lista[0]
    for x in lista:
        if x > m:
            m = x
    return m

print(mayor([3, 9, 2]))    # 9
```

---

## 3. Errores típicos y qué significan

| Error | Qué pasó | Ejemplo |
|---|---|---|
| `SyntaxError` | está mal escrito | falta `:` después del `if` |
| `IndentationError` | la sangría no está bien | el código del `if` sin 4 espacios |
| `NameError` | usaste un nombre que no existe | `prnt("hola")` o una variable sin crear |
| `TypeError` | mezclaste tipos | `"edad: " + 12` (texto + número) |
| `ValueError` | un valor no sirve | `int("hola")` |
| `IndexError` | posición que no existe | `lista[5]` en una lista de 3 |
| `ZeroDivisionError` | dividiste entre 0 | `10 / 0` |
| `KeyError` | clave que no existe en el diccionario | `edades["Pepe"]` |

Para atrapar un error sin que el programa se detenga:
```python
try:
    n = int(input())
except ValueError:
    print("Eso no es un número")
```

---

## 4. Si en vivo algo no te sale

1. **No te quedes callado:** explica el plan aunque falte una línea.
2. **Usa la app:** escribe el código en la Zona libre, ejecútalo y si falla, usa **Paso a paso**
   para encontrar el error. Así demuestras dos cosas a la vez: que sabes depurar y que la app
   sirve justo para eso.
3. **Si de verdad no sabes algo,** dilo con naturalidad:
   > «Esa parte todavía la estoy aprendiendo; justamente está en la sección X de la app. Lo que
   > sí puedo hacer es…»
4. **No inventes.** Es mejor una respuesta parcial y honesta que una equivocada dicha con
   seguridad.

---

## 5. Lista de práctica

- [ ] Los 10 bloques de la sección 1 explicados con tus palabras
- [ ] Los 4 ejercicios de nivel 1 sin mirar
- [ ] Los 5 de nivel 2 sin mirar
- [ ] FizzBuzz y primo explicando cada línea
- [ ] Provocar cada error de la tabla de la sección 3 y leer el mensaje de la app
- [ ] Usar **Paso a paso** con el factorial y explicar cómo cambia `f` en cada vuelta
