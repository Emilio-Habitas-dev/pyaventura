# Glosario técnico de PyAventura

Términos que el jurado podría usar o preguntar, explicados en lenguaje simple. Cada término tiene:
- **Qué es**: la definición.
- **En PyAventura**: dónde aparece en nuestro proyecto.
- **Para decir**: una frase corta lista para responder (cuando hace falta).

---

## 1. La pregunta más probable: ¿qué es front-end y qué es back-end en PyAventura?

**Respuesta corta (memorízala):**

> «El **front-end** es lo que el estudiante ve y toca: las pantallas, botones, el editor y los
> dibujos. Lo hicimos con **Tkinter**. El **back-end** es la lógica que trabaja por detrás:
> ejecutar y corregir el código del estudiante, el paso a paso, guardar el progreso y generar los
> diplomas. Como es una app de escritorio, los dos viven en la misma computadora y se comunican
> directamente, sin internet.»

| Capa | Qué hace | Archivos de PyAventura |
|---|---|---|
| **Front-end** (interfaz) | Pantallas, botones, editor de código, animaciones, lienzo de dibujo, colores, modo oscuro | `pyaventura/ui/` (app.py, pantallas.py, leccion.py, relampago.py, extras.py, dibujo.py, social.py, pasoapaso.py, explicacion.py, widgets.py, iconos.py) |
| **Back-end** (lógica) | Ejecutar y corregir código, paso a paso, dibujo con tortuga, pistas, progreso, logros, tienda, diplomas | `pyaventura/` (ejecutor.py, rastreo.py, tortuga.py, pistas.py, progreso.py, logros.py, tienda.py, certificado.py, librerias.py) |
| **Datos / contenido** | Las lecciones y ejercicios, y los perfiles guardados | `contenido.py`, `contenido_e4a.py`, `contenido_e4b.py`, `retos_dibujo.py`, `personajes.py` · carpeta `datos/` |
| **Herramientas** | Verificar que los 773 ejercicios estén bien | `herramientas/verificar_contenido.py` |

---

## 2. Conceptos generales

### Front-end
- **Qué es:** la parte de un programa con la que interactúa el usuario: lo que se ve, se toca y se lee.
- **En PyAventura:** todas las pantallas hechas con Tkinter.

### Back-end
- **Qué es:** la parte que procesa la información y aplica las reglas, sin que el usuario la vea. En una página web suele estar en un **servidor**; en una app de escritorio está en la misma computadora.
- **En PyAventura:** el motor que corre el código del estudiante, lo corrige, lo explica y guarda el avance.

### Interfaz gráfica (GUI)
- **Qué es:** *Graphical User Interface*: una interfaz con ventanas, botones e imágenes, en vez de solo texto.
- **En PyAventura:** toda la app es una GUI hecha con Tkinter.

### Tkinter
- **Qué es:** la biblioteca **estándar** de Python para crear interfaces gráficas. Es la conexión de Python con **Tk**, un juego de herramientas gráficas clásico. Viene incluida con Python: en Windows y macOS, al instalar Python; en algunas versiones de Linux se instala aparte con el paquete `python3-tk`.
- **En PyAventura:** con Tkinter están hechos las ventanas, botones (`Label`), el editor (`Text`), los dibujos (`Canvas`) y las imágenes pixel art (`PhotoImage`).
- **Para decir:** «Tkinter es el front-end. Lo elegimos porque viene con Python, es liviano y funciona en computadoras viejas sin instalar nada extra.»

### Tk / Tcl
- **Qué es:** Tk es el conjunto de herramientas gráficas que hay debajo de Tkinter, y Tcl es el lenguaje en el que está hecho. No lo programamos directamente: Tkinter lo usa por nosotros.

### Widget
- **Qué es:** cada elemento de una interfaz: un botón, una etiqueta, un cuadro de texto, un lienzo.
- **En PyAventura:** creamos widgets propios, como `Boton`, `EditorCodigo`, `Consola`, `BarraProgreso` y `LienzoTortuga`.

### Aplicación de escritorio vs. aplicación web
- **Qué es:** una app de **escritorio** se instala y corre en la computadora; una app **web** corre en un navegador y normalmente depende de un servidor y de internet.
- **En PyAventura:** es de escritorio a propósito: el problema que resolvemos es la falta de internet.
- **Para decir:** «Una app web no funcionaría justo donde más se necesita: en colegios sin internet.»

### Python
- **Qué es:** un lenguaje de programación muy usado en educación, ciencia de datos, inteligencia artificial y desarrollo web. Se lee casi como inglés simple.
- **En PyAventura:** la app está hecha en Python 3 y además enseña Python.

### Biblioteca (librería) y módulo
- **Qué es:** un **módulo** es un archivo de Python con funciones que se pueden reutilizar. Una **biblioteca** (o librería) es un conjunto de módulos. Se usan con `import`.
- **En PyAventura:** usamos solo la **biblioteca estándar** (lo que trae Python). NumPy y Pandas son opcionales, solo para las secciones de datos.

### Biblioteca estándar
- **Qué es:** los módulos que vienen incluidos con Python sin instalar nada: `tkinter`, `json`, `subprocess`, `math`, `random`, `datetime`, `re`, etc.
- **Para decir:** «No dependemos de librerías externas: todo lo esencial viene con Python.»

### Framework
- **Qué es:** un «armazón» que define cómo se organiza una aplicación (por ejemplo, Django o React). Una biblioteca la llamas tú cuando la necesitas; un framework te dice dónde poner tu código.
- **En PyAventura:** no usamos frameworks; organizamos el código nosotros mismos.

### Arquitectura
- **Qué es:** cómo está organizado un programa en partes y cómo se comunican.
- **En PyAventura:** tres capas: **interfaz** (`ui/`), **lógica** (ejecutor, rastreo, progreso…) y **contenido/datos** (lecciones en archivos de Python, perfiles en JSON).

### Separación de responsabilidades
- **Qué es:** cada parte del programa hace una sola cosa. Así es más fácil de mantener y de cambiar.
- **Ejemplo:** el contenido de las lecciones está separado del código de las pantallas, así que se puede agregar una lección sin tocar la interfaz.

---

## 3. Cómo funciona por dentro (términos técnicos del back-end)

### Proceso / subproceso
- **Qué es:** un programa en ejecución. Un **subproceso** es otro programa que lanza el nuestro.
- **En PyAventura:** el código del estudiante corre en un **subproceso de Python separado** (módulo `subprocess`), así un error o un bucle infinito no traba la app.

### Tiempo límite (timeout)
- **Qué es:** el tiempo máximo que se deja correr algo antes de detenerlo.
- **En PyAventura:** 3 segundos por programa (20 s si usa NumPy/Pandas). Si se pasa, aparece «¿Hay un bucle que nunca termina?».

### Modo aislado de Python (`-I`)
- **Qué es:** una opción de Python que ignora configuraciones y carpetas del usuario al arrancar.
- **En PyAventura:** el código del estudiante se ejecuta con `python -I`.

### Sandbox (caja de arena)
- **Qué es:** un entorno cerrado donde un programa no puede tocar nada fuera de él.
- **En PyAventura:** **no** es un sandbox total. El código corre aislado en otro proceso, con límite de tiempo y de salida, pero tiene los permisos del usuario, igual que en IDLE o Thonny.
- **Para decir:** «Está aislado en otro proceso y con límites; un sandbox completo es una mejora futura.»

### Entrada/salida estándar (stdin/stdout)
- **Qué es:** la entrada estándar (*stdin*) es por donde un programa recibe texto (lo que lee `input()`); la salida estándar (*stdout*) es por donde lo muestra (lo que escribe `print()`).
- **En PyAventura:** la app «escribe» los datos de prueba por stdin y lee por stdout lo que imprime el programa, para compararlo.

### Prueba automática / caso de prueba
- **Qué es:** un dato de entrada junto con la salida que se espera. Si el programa produce esa salida, pasa la prueba.
- **En PyAventura:** cada ejercicio tiene varias pruebas; «Pasaste 2 de 3 pruebas».

### Comparación tolerante
- **Qué es:** comparar dos respuestas ignorando diferencias que no importan.
- **En PyAventura:** acepta «3+4» y «3 + 4», o un texto sin tilde, pero no acepta `true` en lugar de `True`, porque en Python eso es un error.

### Verificador de contenido
- **Qué es:** un programa que revisa automáticamente que todo el contenido esté correcto.
- **En PyAventura:** `herramientas/verificar_contenido.py` ejecuta las 773 soluciones y respuestas: 0 errores.
- **Para decir:** «Ningún ejercicio llega al estudiante sin que la computadora haya comprobado que su respuesta es correcta.»

### Depurador / paso a paso (debugger)
- **Qué es:** una herramienta para ejecutar un programa de a una línea y ver cómo cambian las variables.
- **En PyAventura:** la ventana «Paso a paso» (`rastreo.py` + `ui/pasoapaso.py`).

### `sys.settrace`
- **Qué es:** una función de Python que permite «espiar» la ejecución: Python avisa cada vez que pasa por una línea.
- **En PyAventura:** en cada línea guardamos el número de línea, las variables y lo impreso. Máximo 400 pasos.

### Compilar / `compile()`
- **Qué es:** traducir el código a una forma que Python puede ejecutar. Si el código está mal escrito, falla al compilar con un error de sintaxis, **antes** de ejecutarse.
- **En PyAventura:** el editor usa `compile()` para marcar errores mientras el estudiante escribe, **sin ejecutar** su código.

### Error de sintaxis
- **Qué es:** un error en cómo está escrito el código (falta `:`, un paréntesis sin cerrar…). Es distinto de un error de **lógica**, donde el programa corre pero da un resultado equivocado.

### AST (árbol de sintaxis abstracta)
- **Qué es:** la representación del código como un árbol de partes (funciones, bucles, llamadas…), que un programa puede analizar.
- **En PyAventura:** `pistas.py` analiza la solución con el módulo `ast` para generar la pista «Te sirven: `.split()`, `sorted()`…».

### Expresión regular (regex)
- **Qué es:** un patrón para buscar texto, como `\d+` para «uno o más dígitos».
- **En PyAventura:** se enseña en la Sección 17 y se usa internamente para tapar textos y números en las pistas (`___`).

### JSON
- **Qué es:** un formato de texto para guardar datos organizados (como diccionarios y listas). Es legible por personas y por programas.
- **En PyAventura:** cada perfil es un archivo `.json` en `datos/perfiles/` con su progreso, XP, racha, logros y compras.

### Base de datos
- **Qué es:** un sistema para guardar y consultar muchos datos (MySQL, PostgreSQL, SQLite…).
- **En PyAventura:** **no usamos** base de datos: son pocos datos por estudiante y archivos JSON bastan. Es más simple y no necesita instalar nada.
- **Para decir:** «Para pocos datos locales, un JSON por perfil es más simple y seguro que una base de datos.»

### Persistencia
- **Qué es:** guardar los datos para que no se pierdan al cerrar el programa.

### Escritura atómica
- **Qué es:** guardar primero en un archivo temporal y después reemplazar el original de un solo paso. Si se corta la luz a mitad, el archivo original queda intacto.
- **En PyAventura:** así se guardan los perfiles (`progreso.guardar`).

### Papelera (borrado suave)
- **Qué es:** en vez de borrar de verdad, mover a un lugar de donde se puede recuperar.
- **En PyAventura:** un perfil borrado se puede restaurar durante 14 días (`datos/papelera/`).

### Hilo (thread)
- **Qué es:** una tarea que corre al mismo tiempo que otra dentro del mismo programa.
- **En PyAventura:** el código del estudiante se lanza desde un hilo aparte (`en_segundo_plano`), así la ventana **no se congela** mientras corre.

### Caché
- **Qué es:** guardar un resultado ya calculado para no repetir el trabajo.
- **En PyAventura:** las imágenes pixel art (como la gema) se crean una vez y se reutilizan.

### Debounce (esperar a que deje de escribir)
- **Qué es:** esperar un momento después de la última tecla antes de hacer algo, para no hacerlo en cada pulsación.
- **En PyAventura:** el editor revisa la sintaxis 0,9 s después de que el estudiante deja de escribir.

### Memoización
- **Qué es:** guardar los resultados de una función para no recalcularlos. Se enseña en la Sección 19 (Fibonacci).

### Generación de PDF
- **Qué es:** crear un documento PDF desde un programa.
- **En PyAventura:** los diplomas se generan en PDF con código propio, sin librerías externas (`certificado.py`).

### Sonido sintetizado
- **Qué es:** sonido generado con matemáticas (ondas) en vez de grabado.
- **En PyAventura:** los efectos de sonido (clic, correcto, logro…) son archivos WAV generados por código.

### Rasterizar / IoU (comparar formas)
- **Qué es:** **rasterizar** es convertir líneas en una cuadrícula de puntos (píxeles). **IoU** (intersección sobre unión) mide cuánto se superponen dos formas, de 0 a 100 %.
- **En PyAventura:** para corregir un dibujo, convertimos el del estudiante y el de la solución en cuadrículas y medimos cuánto coinciden. Con 92 % o más es correcto, aunque se haya dibujado con órdenes distintas.

### Turtle (tortuga)
- **Qué es:** un módulo clásico de Python para dibujar moviendo una «tortuga» con órdenes como `forward` y `left`.
- **En PyAventura:** hicimos **nuestra propia versión** que no abre ventanas: registra los trazos y la app los dibuja animados en un `Canvas`.

### Canvas (lienzo)
- **Qué es:** un widget de Tkinter para dibujar figuras: líneas, rectángulos, óvalos y texto.
- **En PyAventura:** los dibujos de la tortuga, los íconos del mapa, las medallas y los personajes.

### Sprite / pixel art
- **Qué es:** un **sprite** es una imagen pequeña de un personaje u objeto, usada en juegos. **Pixel art** es dibujo hecho píxel por píxel.
- **En PyAventura:** los personajes (16 × 16) y la gema (12 × 11) están escritos en código como listas de textos: cada letra es un píxel de un color. La llama de la racha también es un sprite.

### PhotoImage / zoom
- **Qué es:** el tipo de imagen de Tkinter. `zoom` la agranda repitiendo los píxeles, sin difuminar.
- **En PyAventura:** la gema se crea como `PhotoImage` y se agranda con zoom para que el pixel art se vea nítido.

### Escala / DPI
- **Qué es:** el DPI (puntos por pulgada) indica la densidad de la pantalla. Escalar es ajustar el tamaño de todo a la pantalla.
- **En PyAventura:** la interfaz se diseñó para 1280 × 800 y se agranda o achica automáticamente.

---

## 4. Diseño y experiencia

### UI (interfaz de usuario)
- **Qué es:** cómo **se ve**: colores, botones, tipografía, distribución.

### UX (experiencia de usuario)
- **Qué es:** cómo **se siente** usarla: si es clara, fácil, rápida, sin frustración.
- **En PyAventura:** errores en naranja suave (no rojo de castigo), mensajes cortos, atajos de teclado, lecciones de 3–5 minutos, modo ligero, letra grande, modo oscuro.
- **Para decir:** «La UI es cómo se ve; la UX es que un niño de 11 años entienda qué hacer sin que nadie le explique.»

### Accesibilidad
- **Qué es:** que la app la puedan usar más personas, incluidas quienes tienen dificultades visuales o equipos limitados.
- **En PyAventura:** letra grande, modo oscuro, tema de alto contraste en el editor, modo ligero sin animaciones.

### Gamificación
- **Qué es:** usar elementos de juego (puntos, niveles, logros, rachas) para motivar en algo que no es un juego.
- **En PyAventura:** XP y niveles, racha diaria, 7 logros × 5 niveles, reto relámpago, desafío del día, ranking, recompensas con gemas y personajes.

### XP (puntos de experiencia)
- **Qué es:** puntos que se ganan al completar actividades y que suben el nivel.

### Retroalimentación (feedback)
- **Qué es:** la respuesta que recibe el estudiante sobre lo que hizo.
- **En PyAventura:** inmediata y explicada: qué mostró, qué debía mostrar, en qué línea y por qué.

---

## 5. Economía, despliegue y escalabilidad

### Servidor
- **Qué es:** una computadora que está siempre encendida y presta un servicio por internet (páginas web, datos). Normalmente cuesta dinero cada mes.
- **En PyAventura:** **no hay servidor.** Todo corre en la computadora del colegio.

### Nube (cloud)
- **Qué es:** servidores de empresas (Google, Amazon, Microsoft) que se alquilan por uso.
- **En PyAventura:** no se usa; ningún dato sale de la computadora.

### API
- **Qué es:** *Application Programming Interface*: una forma en que un programa le pide datos o servicios a otro (por ejemplo, una API de inteligencia artificial en internet). Muchas cobran por uso.
- **En PyAventura:** **no usamos APIs externas** (costo 0).

### Licencia
- **Qué es:** el permiso legal para usar un software. Algunas se pagan; otras son libres.
- **En PyAventura:** Python y Tkinter tienen licencias libres y gratuitas.

### Software libre / código abierto (open source)
- **Qué es:** software cuyo código se puede ver, usar y modificar.
- **En PyAventura:** está construido sobre software libre (Python y Tkinter).

### Despliegue (deploy)
- **Qué es:** llevar una aplicación a donde la van a usar.
- **En PyAventura:** copiar la carpeta del proyecto (USB o descarga) a la computadora del colegio.

### Instalador / ejecutable / PyInstaller
- **Qué es:** un **ejecutable** es un archivo que se abre con doble clic (`.exe` en Windows). **PyInstaller** es una herramienta que empaqueta un programa de Python con todo lo necesario, para que funcione sin instalar Python.
- **En PyAventura:** es el **siguiente paso** (todavía no está hecho).

### pip
- **Qué es:** el programa que instala librerías de Python.
- **En PyAventura:** NumPy y Pandas se instalan con pip, una sola vez, dentro de la carpeta de la app (`datos/librerias`), sin tocar el resto de la computadora.

### NumPy y Pandas
- **Qué es:** librerías de Python para ciencia de datos: **NumPy** trabaja con números en masa (arrays) y **Pandas**, con tablas de datos (como Excel).
- **En PyAventura:** se enseñan en las secciones 6 y 7; son las únicas dependencias opcionales.

### Escalabilidad
- **Qué es:** la capacidad de crecer (más usuarios, más colegios, más contenido) sin que se rompa ni se dispare el costo.
- **En PyAventura:** como no hay servidores, llevarla a 10 o a 10 000 colegios cuesta lo mismo; y el contenido se amplía agregando ejercicios en archivos.

### Multiplataforma
- **Qué es:** que funcione en varios sistemas operativos.
- **En PyAventura:** Python y Tkinter funcionan en Windows, Linux y macOS. La app se desarrolló y probó en Linux.

### Offline (sin conexión)
- **Qué es:** que funcione sin internet.
- **En PyAventura:** toda la app es offline. Internet solo hace falta, de forma opcional, para instalar NumPy/Pandas una vez, y también hay un comando para instalarlas sin internet.

---

## 6. Inteligencia artificial (por si preguntan)

### Inteligencia artificial (IA)
- **Qué es:** programas que realizan tareas que parecen requerir inteligencia (entender texto, reconocer imágenes, generar código).

### Modelo de lenguaje (LLM)
- **Qué es:** un tipo de IA entrenada con mucho texto que puede conversar y escribir código (por ejemplo, Claude o ChatGPT).

### Asistente de programación con IA
- **Qué es:** una herramienta de IA que ayuda a escribir, revisar y probar código.
- **En PyAventura:** se usó Claude Code como asistente durante el desarrollo. **La app no usa IA mientras funciona:** todo es offline y con motores propios.
- **Para decir:** «Usamos IA como herramienta de desarrollo, como un compañero de programación; nosotros definimos el problema, las funciones, probamos y validamos todo. La app no necesita IA ni internet para funcionar.»

### Algoritmo
- **Qué es:** una receta paso a paso para resolver un problema.
- **En PyAventura:** la corrección tolerante, la comparación de dibujos y la generación de pistas son algoritmos nuestros, no IA.

---

## 7. Certificaciones de referencia

| Sigla | Nombre | Nivel | En PyAventura |
|---|---|---|---|
| **PCEP™** | Certified Entry-Level Python Programmer | Entrada | Referencia de la Etapa 1 |
| **PCED™** | Certified Entry-Level Data Analyst with Python | Entrada (datos) | Referencia de NumPy/Pandas en la Etapa 2 |
| **PCAP™** | Certified Associate Python Programmer | Asociado | Referencia de la Etapa 3 |
| **PCPP1™** | Certified Professional Python Programmer Level 1 | Profesional | Referencia de la Etapa 4 |

Son certificaciones del **Python Institute**. Los diplomas de PyAventura **no son oficiales**:
indican el avance usando esos temarios como referencia, y el propio diploma lo aclara.

---

## 8. Mini resumen para responder en 20 segundos

> «PyAventura es una aplicación de escritorio en **Python**. El **front-end**, lo que se ve, está
> hecho con **Tkinter**, la biblioteca gráfica que viene con Python. El **back-end**, la lógica,
> ejecuta el código del estudiante en un **proceso separado** con límite de tiempo, lo corrige con
> **pruebas automáticas**, lo explica **paso a paso** con `sys.settrace` y guarda el progreso en
> archivos **JSON**. No usa **servidores, APIs ni licencias pagas**, así que funciona **sin
> internet** y su costo por estudiante es cero.»
