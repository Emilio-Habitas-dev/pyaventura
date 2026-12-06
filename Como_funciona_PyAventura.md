# Cómo funciona PyAventura por dentro

Recorrido por el código para responder cualquier pregunta técnica del jurado: dónde está cada
cosa, qué pasa cuando el estudiante pulsa un botón y cómo funciona cada función importante.

---

## 1. Arrancar la app

```bash
python3 main.py
```

`main.py` revisa que haya Python 3.8 o más y Tkinter, ajusta la nitidez en Windows y abre la
ventana principal (`App` en `pyaventura/ui/app.py`).

---

## 2. Mapa de carpetas

```
Python2/
├── main.py                      ← punto de entrada
├── pyaventura/
│   ├── config.py                ← colores, rutas, tiempos límite, notas para aprobar
│   ├── contenido.py             ← etapas 1-3: lecciones, exámenes, relámpago, proyectos, desafíos
│   ├── contenido_e4a.py         ← etapa 4, secciones 16-18
│   ├── contenido_e4b.py         ← etapa 4, secciones 19-20
│   ├── retos_dibujo.py          ← los 10 retos del Estudio de dibujo
│   ├── personajes.py            ← los 10 personajes pixel art (16 × 16)
│   │
│   ├── ejecutor.py              ← corre y CORRIGE el código del estudiante
│   ├── rastreo.py               ← PASO A PASO (sys.settrace)
│   ├── desglose.py              ← desglosa operaciones combinadas una por una
│   ├── tortuga.py               ← nuestra versión de turtle + comparación de dibujos
│   ├── pistas.py                ← pistas por niveles generadas automáticamente
│   ├── progreso.py              ← perfiles, XP, racha, gemas, papelera de 14 días
│   ├── logros.py                ← 7 logros × 5 niveles y sus gemas
│   ├── tienda.py                ← catálogo y compras
│   ├── certificado.py           ← diplomas en PDF
│   ├── sonido.py / sprite.py    ← sonidos y la llama de la racha
│   ├── librerias.py             ← instala NumPy/Pandas dentro de la app
│   │
│   └── ui/                      ← TODA LA INTERFAZ (front-end)
│       ├── app.py               ← ventana principal y navegación entre pantallas
│       ├── pantallas.py         ← elegir perfil (con ranking) e inicio (mapa)
│       ├── leccion.py           ← lecciones, exámenes, proyectos y resultados
│       ├── relampago.py         ← reto relámpago con cuenta regresiva
│       ├── explicacion.py       ← ventana «Explicación detallada»
│       ├── pasoapaso.py         ← visor del paso a paso
│       ├── dibujo.py            ← Estudio de dibujo y lienzo animado
│       ├── social.py            ← recompensas y ranking
│       ├── extras.py            ← logros, diplomas, zona libre, ajustes
│       ├── texto_rico.py        ← resalta el código dentro de las explicaciones
│       ├── iconos.py            ← la gema pixel art
│       └── widgets.py           ← botones, editor, consola, escala de pantalla
├── herramientas/verificar_contenido.py   ← comprueba los 773 ejercicios
└── datos/                       ← se crea solo: perfiles, diplomas, papelera, librerías
```

**Front-end** = carpeta `ui/`. **Back-end** = el resto de `pyaventura/`.

---

## 3. Cómo se escribe una lección (el contenido es «datos»)

Las lecciones no se programan pantalla por pantalla: se **describen** con funciones auxiliares, y la
interfaz las muestra sola. Ejemplo real (simplificado) de `contenido.py`:

```python
leccion("e1l1", "¡Hola, Python!", [
    info("Tu primera orden",                       # tarjeta de teoría
         "La orden print() muestra un mensaje en la pantalla.",
         'print("¡Hola, mundo!")'),                # ejemplo que se puede ejecutar
    escribir("¿Qué se ve en pantalla?", "3 + 4",   # pregunta de respuesta corta
             "Está entre comillas, así que es TEXTO.",
             codigo='print("3 + 4")', es_salida=True),
    programa("Muestra exactamente estas dos líneas: ...",   # ejercicio de programar
             [("", "Me encanta programar\nPython es genial")],   # pruebas: (entrada, salida esperada)
             'print("Me encanta programar")\nprint("Python es genial")',   # solución
             requiere=["print"]),
])
```

Tipos de paso: `info` (teoría), `opcion` (opción múltiple), `escribir` (respuesta corta),
`programa` (escribir código) y `dibujo` (con la tortuga).

**Para decir:** «Agregar una lección es escribir datos, no programar pantallas. Y el verificador
comprueba automáticamente que la respuesta y la solución sean correctas.»

### El verificador
```bash
python3 herramientas/verificar_contenido.py
# → 20 secciones, 100 lecciones. Verificados 773 ejercicios: 0 con fallos.
```
Ejecuta cada solución contra sus pruebas, cada «¿qué imprime?» contra su respuesta, cada ejemplo
de teoría y cada dibujo.

---

## 4. Qué pasa cuando el estudiante pulsa «Comprobar» en un programa

```
leccion.py  _comprobar_programa()
   │  (en otro hilo, para que la ventana no se congele: en_segundo_plano)
   ▼
ejecutor.py  comprobar(ejercicio, codigo)
   │  por cada prueba del ejercicio:
   ├─► ejecutar(codigo, entrada)
   │      lanza:  python -I -c ENVOLTORIO  <código>     (un proceso aparte)
   │      · input() lee los datos de prueba (sin mostrar el mensaje)
   │      · límite: 3 s (20 s con NumPy/Pandas) y 20 000 caracteres de salida
   │      · si hay error, devuelve el tipo y la línea
   ├─► comparar_salida(lo_que_mostró, lo_esperado)     ← comparación tolerante
   └─► si no coincide: diagnosticar(...) arma la «Idea»
   ▼
leccion.py muestra el resultado:
   · bien → «¡Excelente!», suma XP
   · mal  → «La salida no coincide», muestra las dos salidas, y aparecen
            «¿Por qué? Explicación detallada» y los datos de la prueba cargados en Ejecutar
```

### La comparación tolerante (`comparar`, `comparar_salida`)
Acepta diferencias que no importan para aprender:
- espacios de más o de menos (`3+4` = `3 + 4`, pero no `34` = `3 4`),
- tildes («Línea» = «Linea»),
- mayúsculas en texto normal.

Y **no** acepta lo que sí importa en Python: `true` en vez de `True`.

### Respuestas «por resultado» (`mismo_resultado`)
En preguntas cuya respuesta es una expresión (`t // 60`), si el estudiante escribe otra forma
(`int(t / 60)`), se **ejecutan las dos** y se comparan los resultados.

---

## 5. Explicación detallada (`ui/explicacion.py`)

- **En opción múltiple y respuesta corta:** tu respuesta, la correcta, el «Por qué» y el código
  ejecutado **paso a paso**.
- **En programas:**
  - Compara la salida **línea por línea** («Línea 1: mostró 24, debía mostrar 0»).
  - Si hubo error, muestra **la línea donde se detuvo** Python.
  - Botones «Ver mi programa paso a paso» y «Ver la solución explicada», los dos **con la
    misma entrada** que falló.
- **En proyectos:** ver la solución deja esa parte en 30 puntos. En el examen de salto, solo se
  ve al acabarse los intentos.

---

## 6. Paso a paso (`rastreo.py`, `desglose.py`, `ui/pasoapaso.py`)

1. El programa corre en un proceso aparte con `sys.settrace(...)`: Python avisa **cada vez que va a
   ejecutar una línea**.
2. En cada aviso se guarda un «paso»: número de línea, **variables** en ese momento, lo impreso
   hasta ahí y, si sale de una función, lo que devuelve.
3. Máximo **400 pasos**, para que un bucle infinito no trabe nada.
4. **Desglose** (`desglose.py`): si la línea tiene una operación combinada, se calcula **una parte
   por vez**:
   ```
   print(int(a) * b + int(a + "0"))
   → print(int('7') * 3 + int('7' + '0'))
   → print(7 * 3 + int('7' + '0'))
   → print(21 + int('70'))  → print(21 + 70) → print(91)
   ```
   Para eso analiza la línea con el módulo `ast` (el «árbol» del código) y evalúa las partes de
   adentro hacia afuera. **No desglosa** líneas con `input()`, funciones propias o cambios como
   `append`, porque calcularlas otra vez cambiaría lo que hace el programa.
5. El visor muestra el código con la línea resaltada, las variables (las que cambiaron en verde),
   el cálculo y la salida. Se recorre con ◀ ▶ o las flechas del teclado.

---

## 7. Errores marcados mientras escribe (`widgets.py`: `error_sintaxis`)

0,9 s después de la última tecla, el editor hace `compile(codigo)`. Eso **revisa sin ejecutar**. Si
hay error de sintaxis, marca la línea en rojo y traduce el mensaje («expected ':'» → «Falta «:» al
final de la línea»). Si el error está en la línea que el estudiante está escribiendo, espera unos
segundos más para no molestar.

---

## 8. Pistas por niveles (`pistas.py`)

- **Pista 1, la idea:** la pista escrita a mano o, si no hay, se analiza la solución con `ast` para
  decir qué herramientas usar («Vas a necesitar un bucle for. Te sirven: .split(), sorted()»).
- **Pista 2, la estructura:** la solución con las líneas de control (`for ... in ...:`, `if ...:`) y
  `# ...` en lo demás. En soluciones de una línea, tapa textos y números con `___`.
- **Después:** «Ver solución». En los proyectos, cada pista resta 10 puntos.

---

## 9. Dibujo (`tortuga.py`, `ui/dibujo.py`)

Un módulo `turtle` propio que **anota los trazos** en vez de abrir una ventana. La app los dibuja
animados en un `Canvas`. Para corregir **rasteriza** los dos dibujos (los convierte en una cuadrícula
de puntos) y mide cuánto se superponen: con **92 % o más**, aprobado. Más detalle en `Turtle.md`.

---

## 10. Progreso y datos (`progreso.py`)

Cada perfil es un archivo JSON en `datos/perfiles/`. Resumido:
```json
{
  "nombre": "Emilio", "xp": 172,
  "lecciones": {"e1l1": {"completada": true}},
  "racha": {"actual": 1, "maxima": 1, "ultimo_dia": "2026-10-24"},
  "logros": {"lecciones": 1},
  "tienda": {"gastado": 0, "bonus": 30, "comprados": ["pj_explorador"]},
  "ajustes": {"oscuro": false, "sonido": true}
}
```
- **Escritura atómica:** se escribe en un archivo temporal y se reemplaza de un golpe. Si se corta la
  luz, el archivo no se corrompe.
- **Racha:** si practicaste ayer y hoy, sube; si pasa un día sin practicar, se apaga.
- **Papelera:** «Eliminar» mueve el perfil a `datos/papelera/` y se puede restaurar durante
  **14 días**; después se borra solo.
- **Nivel:** el nivel 1 necesita 100 XP y cada nivel siguiente, 50 más.

---

## 11. Gemas, logros y recompensas

- **Gemas** = `XP ÷ 10` + gemas de logros − lo gastado (`progreso.gemas`).
- **Logros** (`logros.py`): 7 logros × 5 niveles. Cada nivel se reclama una vez: Bronce 5,
  Plata 10, Oro 15, Platino 20, Diamante 30.
- **Tienda** (`tienda.py`): personajes, colores, marcos, títulos y temas del editor. Todo es
  visual. El tema del editor cambia también los colores del código en las explicaciones.
- **Ranking:** compara los perfiles de la computadora por XP de la semana (se reinicia los lunes),
  XP total y mejor racha.

---

## 12. Otros detalles que pueden preguntar

| Tema | Cómo funciona |
|---|---|
| Diplomas | `certificado.py` escribe el PDF «a mano» (comandos PDF), sin librerías |
| Sonidos | archivos WAV generados con ondas; se reproducen con la herramienta de sonido de cada sistema |
| Personajes y gema | pixel art escrito como textos (cada letra = un píxel de un color) |
| Escala de pantalla | todo se diseñó para 1280 × 800 y se agranda o achica según la pantalla |
| Modo oscuro | `config.aplicar_paleta` cambia los colores; las pantallas se redibujan |
| NumPy / Pandas | `librerias.py` los instala una vez con pip dentro de `datos/librerias` |
| Examen de salto | 2 preguntas cortas + 1 programa por sección intermedia + el examen completo de la sección destino; con 75 %, las secciones quedan completas |

---

## 13. Las 5 frases técnicas para memorizar

1. «El código del estudiante corre en **otro proceso**, con límite de tiempo: un error nunca traba la app.»
2. «Se corrige con **varias pruebas automáticas** y una comparación tolerante.»
3. «El paso a paso usa **`sys.settrace`** y desglosa las operaciones con el **árbol del código** (`ast`).»
4. «Los dibujos se corrigen **comparando la forma**, no el código.»
5. «El contenido son **datos verificados**: 773 ejercicios comprobados automáticamente.»
