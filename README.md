# PyAventura · Aprende Python jugando

Aplicación de escritorio para **cualquier persona que quiera aprender Python**, pensada
especialmente para estudiantes de colegio (desde 6.º grado). Enseña con lecciones cortas,
retos de razonamiento, racha diaria, logros y diplomas, y funciona sin internet.

## Descargar

En [Releases](https://github.com/Emilio-Habitas-dev/pyaventura/releases) está el ejecutable
para cada sistema. No hace falta instalar Python, funciona sin internet y ya trae NumPy y Pandas.

| Sistema | Archivo | Cómo abrirlo |
|---|---|---|
| Linux | `PyAventura-linux` | `chmod +x PyAventura-linux` y luego abrirlo |
| Windows | `PyAventura-windows.exe` | Si aparece «Windows protegió su PC»: «Más información» → «Ejecutar de todas formas» |
| macOS (Intel y Apple Silicon) | `PyAventura-macos.zip` | Descomprimir y, la primera vez, clic derecho → «Abrir» (en M1 o más nuevos puede pedir instalar Rosetta) |

En Linux y Windows el progreso se guarda en una carpeta `datos` junto al ejecutable (se
puede llevar en una USB); en macOS, en `~/.pyaventura`.

### Tenerla en el escritorio y en el menú de aplicaciones

La app no crea accesos directos sola. Se hace una vez, así:

**Windows**
1. Crea una carpeta para la app (por ejemplo `Documentos\PyAventura`) y mueve ahí
   `PyAventura-windows.exe`. Ahí también se guardará la carpeta `datos` con el progreso.
2. Clic derecho sobre el `.exe` → «Mostrar más opciones» (Windows 11) → «Enviar a» →
   «Escritorio (crear acceso directo)».
3. Opcional: clic derecho → «Anclar a Inicio» o «Anclar a la barra de tareas».

**macOS**
1. Abre `PyAventura-macos.zip` y arrastra **PyAventura** a la carpeta **Aplicaciones**: así
   aparece en el Launchpad.
2. La primera vez ábrela con clic derecho → «Abrir».
3. Opcional: arrástrala desde Aplicaciones al Dock.

**Linux** (Ubuntu y otros escritorios). Copia esto en una terminal, después de descargar
`PyAventura-linux`:

```bash
# 1. Una carpeta propia para la app (ahí también se guardará el progreso)
mkdir -p ~/PyAventura
mv "$(xdg-user-dir DOWNLOAD)/PyAventura-linux" ~/PyAventura/
chmod +x ~/PyAventura/PyAventura-linux

# 2. El ícono (la Serpiente Py en pixel art)
mkdir -p ~/.local/share/icons ~/.local/share/applications
curl -L -o ~/.local/share/icons/pyaventura.png \
  https://raw.githubusercontent.com/Emilio-Habitas-dev/pyaventura/main/assets/icono.png

# 3. El acceso directo en el menú de aplicaciones
cat > ~/.local/share/applications/pyaventura.desktop << EOF
[Desktop Entry]
Type=Application
Name=PyAventura
Comment=Aprende Python jugando
Exec=$HOME/PyAventura/PyAventura-linux
Path=$HOME/PyAventura
Icon=$HOME/.local/share/icons/pyaventura.png
Terminal=false
Categories=Education;
StartupWMClass=Pyaventura
EOF

# 4. Opcional: también en el escritorio
mkdir -p "$(xdg-user-dir DESKTOP)"
cp ~/.local/share/applications/pyaventura.desktop "$(xdg-user-dir DESKTOP)/"
chmod +x "$(xdg-user-dir DESKTOP)/pyaventura.desktop"
```

- Ya aparece en el menú de aplicaciones (tecla Super → «PyAventura»). Para dejarla en la barra
  lateral: clic derecho sobre el ícono → «Fijar en el tablero».
- En Ubuntu, el ícono del escritorio se activa la primera vez con clic derecho → «Permitir
  ejecutar».
- Si ves el ícono viejo o ninguno, cierra sesión y vuelve a entrar.

Los ejecutables se crean con GitHub Actions (`.github/workflows/ejecutables.yml`) usando
`herramientas/empaquetar.py`.

## Cómo ejecutarla desde el código

```bash
python3 main.py
```

- Requiere **Python 3.8 o más reciente** con Tkinter (ya viene incluido en Windows y macOS).
- En Linux, si falta Tkinter: `sudo apt install python3-tk`
- **No hace falta instalar nada más** ni tener internet, salvo para las secciones 6 y 7
  (NumPy y Pandas): la app ofrece instalarlas con un botón la primera vez
  (ver «Ciencia de datos» más abajo). Las secciones 8 a 15 solo usan lo que ya viene con Python.

## Pantalla y tamaño

- La app se abre **maximizada** (ocupa toda la pantalla sin tapar la barra de tareas).
- **F11**: pantalla completa real (sin bordes). **Esc**: volver a maximizada.
- **Escala automática**: según la resolución, todo (letras, botones, dibujos, la llama)
  crece o se achica en proporción. Diseño base 1280×800 → una laptop de 1366×768 usa
  ~0.96, un monitor Full HD ~1.35 y una pantalla 4K hasta 2.5. En Windows se activa el
  modo nítido (DPI) para que las letras no se vean borrosas.
- «Letra grande» (en Ajustes) se suma a la escala automática.

## Sonidos

Clics suaves en los botones, un sonido de acierto y otro de error (suave, sin regañar), y una
**celebración** al terminar una lección, proyecto, reto o desafío (con un brillo extra si hay
logros nuevos o se sube de nivel). Se apagan en **Ajustes → Sonidos**.

- Son WAV pequeños (143 KB en total) creados con `herramientas/generar_sonidos.py`: sin
  descargas ni licencias. Para cambiarlos ver `assets/sonidos/LEEME.txt`.
- Se reproducen sin librerías extra: `winsound` en Windows, `paplay`/`pw-play`/`aplay` en
  Linux y `afplay` en macOS. Nunca frenan la interfaz; sin parlantes, la app sigue igual.

## Pensada para equipos de gama baja

- Interfaz en Tkinter: no usa GPU ni navegador. Arranca en ~1 s y usa ~35 MB de RAM.
- Las pantallas se destruyen al cambiar, así que la memoria no crece con el uso.
- La animación de la racha usa un único temporizador y cuadros guardados en caché.
- **Modo ligero** (en Ajustes): desactiva las animaciones para equipos muy lentos.
- **Letra grande** (en Ajustes) para mejorar la lectura.
- El código del estudiante corre en un proceso aparte con límite de 3 s, así un bucle
  infinito nunca congela la ventana.

## Contenido: 4 etapas, 20 secciones

La app tiene **4 etapas**. Cada etapa tiene 5 **secciones** y entrega un **DIPLOMA** (PDF con
nombre, nivel, promedio, fecha y código de verificación) cuando se aprueban los proyectos
finales de todas sus secciones.

**Etapa 1 · Fundamentos de Python** → diploma «Programador/a Python · Nivel de entrada» (temario PCEP™)

| Sección | Tema | Insignia |
|---|---|---|
| 1 | Despegue: print, números, variables, tipos, input | Principiante I · Chispa |
| 2 | Decisiones: if, elif, else, and/or/not | Principiante II · Llama |
| 3 | Bucles: while, for, range, break, continue | Básico I · Fuego |
| 4 | Listas y textos | Básico II · Volcán |
| 5 | Funciones, diccionarios y try/except | Nivel de entrada · Estrella |

**Etapa 2 · Python para datos y módulos** → diploma «Analista de datos Python · Nivel de entrada» (PCED™ + biblioteca estándar)

| Sección | Tema | Insignia |
|---|---|---|
| 6 | NumPy: arrays, estadísticas, filtros, arange, tablas 2D | Analista de datos I · Cometa |
| 7 | Pandas: Series, DataFrames, filtros, ordenar, agrupar, CSV | Analista de datos II · Galaxia |
| 8 | math y random: módulos, import, redondeos, azar, semillas, simulaciones | Mago del azar |
| 9 | time y datetime: pausas, cronómetros, fechas, días entre fechas, formatos | Guardián del tiempo |
| 10 | Archivos y JSON: open, leer/escribir, json, os.path, FileNotFoundError | Archivista |

**Etapa 3 · Python avanzado: objetos y algoritmos** → diploma «Programador/a Python · Nivel asociado» (temas del PCAP™)

| Sección | Tema | Insignia |
|---|---|---|
| 11 | Tuplas, conjuntos y comprensiones: tuple, set, & \| -, comprensiones, zip, enumerate | Coleccionista |
| 12 | Funciones poderosas: valores por defecto, *args, lambda, sorted(key=…), map, filter, recursión | Hechicero de funciones |
| 13 | Clases y objetos: class, __init__, self, métodos, __str__, listas de objetos | Arquitecto de objetos |
| 14 | Herencia y más POO: herencia, super(), polimorfismo, __eq__/__lt__/__len__, excepciones propias | Maestro de la herencia |
| 15 | Algoritmos: búsqueda lineal y binaria, burbuja, selección, eficiencia | Algoritmista |

**Etapa 4 · Python profesional: estructuras y algoritmos** → diploma «Programador/a Python · Nivel profesional inicial» (temas del PCPP1™)

| Sección | Tema | Insignia |
|---|---|---|
| 16 | Colecciones pro: Counter, defaultdict, deque, namedtuple, pilas y colas | Experto en colecciones |
| 17 | Texto y patrones: find, isdigit, formato con f-strings, expresiones regulares (re) | Cazador de patrones |
| 18 | Iteradores y generadores: iter, next, yield, any/all, zip(*), itertools | Maestro de generadores |
| 19 | Recursión y divide y vencerás: listas y textos, merge sort, quicksort, Hanói, memoización | Estratega recursivo |
| 20 | Grafos y laberintos: cuadrículas, grafos, BFS, caminos más cortos, DFS, islas | Explorador de grafos |

- 100 lecciones de 3-5 minutos (2 tarjetas de teoría + 4-6 ejercicios), 20 retos relámpago,
  20 proyectos finales, exámenes para saltar secciones y 60 desafíos del día.
- Tipos de ejercicio: opción múltiple, «¿qué imprime?», completar código y escribir
  programas que se comprueban solos con varias pruebas.
- Problemas de razonamiento marcados en amarillo en cada lección.
- Si fallas una pregunta vuelve a aparecer al final de la lección.
- Cada sección termina con un **proyecto práctico de razonamiento** (ver abajo); con 70 % o
  más se aprueba y se avanza hacia el diploma de la etapa.

## Desafío del día

En la pantalla de inicio aparece cada día un **problema de programación nuevo** con una
pequeña historia (45 desafíos, 3 por sección, que van rotando).

- Se elige según la sección en la que va el estudiante: nunca pide algo que aún no aprendió.
  Quienes van en la misma sección reciben el mismo desafío ese día (¡para comentarlo en clase!).
- Premio: **+30 XP**, y **+10 extra** si se resuelve al primer intento y sin pista. Ver la
  solución (disponible tras 3 intentos) da solo 5 XP. Suma a la racha y a los logros.
- La tarjeta muestra si ya se hizo, cuánto falta para el próximo y los últimos 7 días.
- Después de completarlo se puede repetir como práctica (sin XP extra).

## Saltar secciones con un examen

Quien ya sabe programar no tiene que empezar desde cero: cada sección no superada tiene el
botón **«Saltar con examen»** (incluso las bloqueadas).

- Para saltar **una** sección: su examen completo (6-7 preguntas).
- Para saltar **varias** de una vez (p. ej. de la 1 a la 3): 3 preguntas de cada sección
  intermedia (2 cortas + 1 programa) más el examen completo de la última.
- Se aprueba con **75 %**. Cada pregunta se responde una sola vez, los programas tienen
  hasta 3 intentos y no hay pistas.
- Al aprobar, las secciones quedan como «Saltada con examen» y se abre la siguiente. Sus
  lecciones quedan todas abiertas para repasar, y su proyecto final sigue disponible: el
  diploma de la etapa siempre requiere aprobar los proyectos.
- Si no se aprueba, no pasa nada: se puede seguir con las lecciones o reintentar.

## Reto relámpago (pensamiento rápido)

Antes del proyecto final, cada sección tiene un **reto relámpago**: 10 preguntas cortas
(«¿qué imprime?», cálculos mentales) con **cuenta regresiva** de 12 a 30 segundos cada una.
Se responde escribiendo y pulsando Enter.

- Acierto: 10 puntos + los segundos que sobran. Desde 3 aciertos seguidos, +5 de combo.
- Estrellas: ★ 40 % de aciertos, ★★ 70 %, ★★★ 90 %. Se guarda el récord de cada sección.
- Al final se muestran las preguntas falladas con su respuesta, para repasar.
- Completarlo con **cualquier** puntaje abre el proyecto final (la presión del tiempo
  nunca bloquea el avance). Un reto con ★★★ cuenta para el logro «Rayo Veloz».

**Reto legendario.** Al jugar el reto relámpago de una sección, su rayo del mapa se vuelve
morado (con «NUEVO» hasta probarlo): es el **reto legendario**. Tiene 20 preguntas distintas a
las del relámpago (de las lecciones y el examen de la sección y de las anteriores; si faltan,
se generan «¿qué imprime?» con su respuesta calculada), **12 segundos** cada una y **puntos
dobles**. Responderlas todas bien da +60 XP extra la primera vez y deja el rayo dorado. Saltar
una sección con el examen no lo abre: hay que jugar el relámpago.

## Proyectos finales

Cada proyecto es un problema real con una historia, en **3 partes que se construyen una
sobre otra**: el código que el estudiante escribe en una parte pasa al editor de la
siguiente, así su programa va creciendo como en un proyecto de verdad. Cada parte se
comprueba con varias pruebas automáticas, incluidos casos límite.

| Sección | Proyecto | Qué hay que razonar |
|---|---|---|
| 1 | El kiosko de la escuela | ventas, meta y cajas de 6 con `//` y `%` |
| 2 | El robot taquillero del cine | edades límite, día de promoción y descuentos combinados |
| 3 | El cronómetro del entrenador | mejor vuelta y mejoras sin usar listas |
| 4 | Detectives de mensajes secretos | invertir, cifrar y contar palabras exactas |
| 5 | El banco de la clase | saldos con diccionarios, retiros y líneas con errores |
| 6 | La estación meteorológica | resumen, días de calor y comparar semanas con NumPy |
| 7 | La liga de fútbol escolar | estadísticas, partido más emocionante y tabla de puntos |
| 8 | La feria de los dados | tiradas con semilla, reglas de ganar/perder y simular partidas |
| 9 | El organizador de eventos | días que faltan, día de la semana, semanas y recordatorio |
| 10 | El ranking del videojuego | guardar y cargar puntajes en JSON y mostrar el podio |
| 11 | El club de lectura | libros en común, recomendaciones y estadísticas con conjuntos |
| 12 | La máquina de calificaciones | promedios con *args, ranking con lambda y aprobados con filter |
| 13 | Mascota virtual | una clase con estado que cambia al comer y jugar |
| 14 | El zoológico de objetos | herencia, polimorfismo, isinstance y una excepción propia |
| 15 | El buscador de la biblioteca | búsqueda lineal vs. binaria y ordenamiento burbuja |

**Nota del proyecto:** cada parte vale 100 puntos; cada intento fallido o pista resta 10
(mínimo 50) y ver la solución deja la parte en 30. Se puede repetir el proyecto las veces
que se quiera para mejorar la nota.

> Los niveles toman como referencia los temarios del **Python Institute**: **PCEP™**
> (programador de nivel de entrada) para la Etapa 1, **PCED™** (analista de datos de
> nivel de entrada) para NumPy y Pandas en la Etapa 2 y **PCAP™** (programador asociado)
> para la Etapa 3 y **PCPP1™** (programador profesional) para la Etapa 4. Los diplomas son educativos: indican el avance, pero no reemplazan los
> exámenes oficiales.

## Ayudas para aprender

- **Guardar y continuar después:** en las lecciones y los proyectos, la app guarda el avance al
  empezar cada pregunta (con el código que se estaba escribiendo). Si se cierra o se apaga la
  computadora, al abrir el perfil se continúa en la misma pregunta. «Guardar y salir» guarda y
  cierra la app; la ✕ sale sin guardar. Se apaga en **Ajustes → Guardar el avance de las
  lecciones**. Los exámenes de salto y el desafío del día no se guardan a medias.
- **Borrar código:** junto a cada editor; deja el código como al empezar y durante unos segundos
  ofrece «Deshacer».
- **Atajos de teclado en el editor:** **Ctrl+E** ejecuta (o dibuja), **Ctrl+P** abre el paso a
  paso, **Ctrl+Supr** borra el código y **Ctrl+Z**, justo después, lo recupera (si no, deshace
  como siempre). No aparecen escritos en la pantalla: al dejar el mouse sobre un botón se ve una
  ayuda breve con su atajo. Se apagan en **Ajustes → Atajos de teclado en el editor**.
- **Terminal en la Zona libre:** el programa corre como en Python: `input("¿Nombre? ")` muestra
  su pregunta y espera a que la persona escriba en la terminal y pulse Enter. Los datos del
  cuadro «Datos ya escritos» se usan primero. Lo que se ingresa aparece en amarillo, y el botón
  «Detener» corta un programa que no termina.
- **Exportar a .py (Zona libre):** guarda el programa como un archivo `.py` que funciona en
  Visual Studio Code o cualquier editor. Si importa una librería que no viene con Python
  (NumPy, Pandas, Pillow…), al lado del `import` aparece el comando para instalarla
  (`pip install …`). Si usa turtle, se agrega `turtle.done()` para que la ventana no se cierre
  (`pyaventura/exportar.py`).
- **Paso a paso:** en los ejemplos de teoría, en los ejercicios de programar y en la Zona libre.
  Ejecuta el programa línea por línea y muestra las variables y la salida en cada paso
  (◀ ▶ o las flechas del teclado). Muestra hasta 400 pasos. Las operaciones combinadas se
  calculan de a una parte: `int(a) * b + int(a + "0")` → `int('7') * 3 + ...` → `21 + 70` → `91`
  (`pyaventura/desglose.py`). Las líneas con input(), funciones propias o cambios de datos no se
  desglosan, para no ejecutarlas dos veces.
- **Explicación detallada:** al equivocarse aparece «¿Por qué? Explicación detallada». Muestra la
  respuesta dada y la correcta, el porqué y la ejecución paso a paso del código. En los
  programas compara la salida línea por línea, indica dónde se detuvo Python y permite ver el
  programa propio o la solución paso a paso con la misma entrada.
- **Pistas por niveles:** Pista 1 (la idea), Pista 2 (la estructura del código, con «# ...» en
  lo que falta) y después la solución. En los proyectos cada pista resta 10 puntos.

## Código resaltado en las explicaciones

En las tarjetas de teoría, los enunciados y la explicación detallada, lo que es código
(`print()`, `True`, `==`, `a[a > 5]`, `for i in range(5)`, las variables del ejemplo…) aparece como
un «chip» con el fondo y los colores del editor (`pyaventura/ui/texto_rico.py`). Usa el tema del
editor que el estudiante tenga puesto: si canjea otro en Recompensas, las explicaciones cambian de
colores también.

## Estudio de dibujo (turtle)

Botón «Dibujo» en la pantalla de inicio. Se programa con `import turtle` y el dibujo aparece
animado en la app (no abre ventanas aparte: la app trae su propia versión de turtle). Tiene 10
retos (cuadrado, triángulo, escalera, estrella, polígono a pedido, espiral, casa, flor,
cuadrícula y árbol fractal) y un lienzo libre.
Además hay ejercicios de dibujo dentro de las lecciones de las secciones 3, 5 y 12. Un reto se supera si la FORMA coincide con la
figura gris de referencia (los colores son libres). Cada reto nuevo da 15 XP.

## Recompensas, ranking y modo oscuro

- **Personajes pixel art:** 10 personajes de 16 × 16 dibujados con código (`pyaventura/personajes.py`):
  Explorador (gratis), Gato, Robot, Ninja, Pirata, Fantasma, Astronauta, Mago, Serpiente Py y
  Dragón. Cada uno es una lista de textos donde cada letra es un píxel; la «P» toma el color del
  perfil. Reemplazan la inicial en el avatar.
- **Gemas:** la gema también es pixel art hecho con código (`pyaventura/ui/iconos.py`), con dos cuadros
  para un destello animado. Aparece en la barra superior (clic → Recompensas), en los precios y en los
  resultados («+N gemas»).
- **Animaciones de avatar:** en Recompensas (Saltito 30, Flotar 40, Latido 50,
  Destellos 90, Arcoíris 140, o «Quieto»). Se ven en el avatar del inicio, los perfiles y el ranking.
  Solo se redibuja cuando el cuadro cambia, y el modo ligero las deja quietas.
- **Regalo por subir de nivel:** al llegar al nivel 2 se suman 5 gemas y en cada nivel siguiente 10,
  automáticamente. No se explica en la interfaz: solo aparece «+N gemas» durante 2 segundos.
- **Gemas por logros:** cada nivel de logro se reclama en la pantalla Logros: Bronce 5, Plata 10,
  Oro 15, Platino 20 y Diamante 30 gemas (botón por logro o «Reclamar todo»). El botón Logros del
  inicio muestra cuántas gemas hay pendientes.
- **Recompensas:** 1 gema por cada 10 XP ganados. Se compran personajes, colores de avatar, marcos (bronce a
  arcoíris), títulos que aparecen junto al nombre y temas del editor (Océano, Bosque, Dulce,
  Alto contraste). Todo es visual: no da ventajas.
- **Ranking:** aparece en la pantalla de elegir perfil y en el botón «Ranking». Compara los perfiles de la computadora por XP de la semana (se reinicia el
  lunes), XP total y mejor racha.
- **Premios del ranking:** cada lunes se premia la semana que terminó según la XP de la semana:
  1.º 30, 2.º 20 y 3.º 10 gemas. Los empates comparten el puesto. Hace falta que haya 2 perfiles
  o más y más de 0 XP. Se calculan al abrir la pantalla de perfiles (`datos/ranking.json` recuerda
  qué semanas ya se premiaron). Al entrar a su perfil, el ganador ve «¡Tienes un premio esperando!»
  con el botón «Reclamar +N gemas»; al reclamar aparece «¡Felicidades! Quedaste en … lugar».
- **Modo oscuro:** en Ajustes. La pantalla de elección de perfil siempre usa colores claros.

## Perfiles borrados

Eliminar un perfil lo manda a la papelera (`datos/papelera`). Durante **14 días** aparece en
«Perfiles borrados» en la pantalla de inicio y se puede restaurar con todo su progreso.
Pasado ese plazo se elimina definitivamente.

## El editor de código

Mientras se escribe, el editor revisa la sintaxis (sin ejecutar nada) y marca la línea con
error, con un mensaje claro: falta «:», paréntesis sin cerrar, comillas sin cerrar, sangría,
= en vez de ==... Si el error está en la línea que se está escribiendo, espera unos segundos.

## Ciencia de datos (secciones 6 y 7)

- Al entrar por primera vez, la app muestra un botón **«Instalar NumPy y Pandas»**.
  Se instalan con pip en `datos/librerias/` (~140 MB, necesita internet): no piden
  contraseña ni modifican el Python del sistema.
- Sin internet en clase, el profesor puede instalarlas una vez con el comando que
  muestra esa misma pantalla, o instalar `numpy` y `pandas` en el Python del equipo.
- La ventana de la app **nunca carga pandas**: solo lo usa el proceso que ejecuta el
  código del estudiante. Así la app sigue usando ~35 MB de RAM.
- Con NumPy/Pandas el límite de tiempo sube a 20 s, porque cargarlos es lento en
  computadoras modestas.

## Guardar los diplomas

La app guarda cada diploma en `datos/certificados/`. Al ganarlo se abre la ventana
«¿Dónde guardas tu diploma?» para guardar una copia donde el estudiante quiera (empieza en
Documentos). En la pantalla Diplomas, «Guardar una copia…» permite hacerlo de nuevo.

## Racha y logros

- **Racha**: sube 1 por cada día con al menos una lección o proyecto. Si pasa un día
  entero sin practicar, se reinicia.
- **Subir de nivel**: aparece una celebración con confeti, «¡Subiste de nivel!» y el botón
  para reclamar las gemas de regalo (5 al llegar al nivel 2 y 10 en los siguientes). Si se
  cierra la app sin reclamarlas, la celebración vuelve a aparecer al abrirla.
- **7 logros con 5 niveles cada uno** (Bronce, Plata, Oro, Platino, Diamante):
  Llama Eterna (racha), Estudiante Estrella (lecciones), Mente Brillante (razonamiento),
  Manos al Código (programas), Perfeccionista (lecciones sin errores),
  Rayo Veloz (lecciones rápidas o relámpagos ★★★) y Maestro de Proyectos (proyectos finales aprobados).

## Poner tu propio spritesheet de la racha

1. Copia tu PNG en `assets/racha/`.
2. Edita `assets/racha/racha.json` (tamaño de cada cuadro, fila, número de cuadros, fps).
3. Instrucciones detalladas en `assets/racha/LEEME.txt`.

Si el archivo falta o tiene un error, la app usa una llama de reemplazo y sigue funcionando.

## Datos

- Progreso: `datos/perfiles/` (un archivo JSON por estudiante; varios perfiles por equipo).
- Diplomas (PDF): `datos/certificados/`.
- Si la carpeta de la app no permite escribir, se usa `~/.pyaventura/`.
- Para guardar en otra carpeta (por ejemplo una carpeta de red del colegio), define la
  variable de entorno `PYAVENTURA_DATOS`.
- **Llevar el progreso a otra computadora:** en **Ajustes → Exportar mi progreso** se crea un
  archivo `.pyaventura` con el perfil y sus diplomas. En la otra computadora se abre con
  **Importar progreso** (o **Importar un perfil** en la pantalla de perfiles). Si el perfil ya
  existe, la app pregunta y deja el anterior en «Perfiles borrados» durante 14 días.
- **Protección de la computadora:** los programas de los estudiantes corren en su carpeta de
  práctica (`datos/practica/`). Ahí pueden crear, cambiar y borrar archivos (como piden las
  lecciones de archivos); fuera de ella solo pueden leer, y no pueden ejecutar otros programas
  (`os.system`, `subprocess`). Lo vigila un *audit hook* de Python que el código no puede quitar.

## Para docentes / desarrolladores

- El contenido está en `pyaventura/contenido.py` y es fácil de editar o ampliar.
- `python3 herramientas/verificar_contenido.py` ejecuta todas las soluciones y
  respuestas para confirmar que el contenido no tiene errores.
- `python3 herramientas/generar_sprite_ejemplo.py` vuelve a crear la llama de ejemplo.

```
main.py                    punto de entrada
pyaventura/
  contenido.py             etapas, secciones, lecciones, proyectos y desafíos
  ejecutor.py              ejecuta y comprueba el código de forma segura
  progreso.py              perfiles, XP, niveles y racha
  logros.py                7 logros × 5 niveles
  certificado.py           generador de diplomas en PDF (sin dependencias)
  librerias.py             detecta e instala NumPy y Pandas
  sprite.py                animación del spritesheet
  ui/                      pantallas (Tkinter)
assets/racha/              spritesheet y su configuración
herramientas/              verificación de contenido y sprite de ejemplo
```

### Adaptar los cursos

Los profesores pueden cambiar, quitar o agregar lecciones y ejercicios para sus clases:

1. Edita `pyaventura/contenido.py` (etapas 1 a 3), `pyaventura/contenido_e4a.py` o
   `pyaventura/contenido_e4b.py` (etapa 4). Cada lección es una lista de pasos: teoría,
   preguntas y ejercicios con sus pruebas.
2. Ejecuta `python3 herramientas/verificar_contenido.py`. Si algo no funciona, dice qué
   ejercicio falla y por qué, antes de que llegue a un estudiante.
3. Si compartes tu versión, menciona que se basa en PyAventura y publícala con la misma
   licencia (CC BY-SA 4.0).

## Licencia

PyAventura es software libre y gratuito, con dos licencias:

| Parte | Licencia | Qué permite |
|---|---|---|
| **Código de la app** | [GNU GPL v3](LICENSE) | Usarla, copiarla, modificarla y compartirla. Las versiones modificadas que se compartan deben seguir siendo libres, con su código. |
| **Contenido de los cursos** (`contenido.py`, `contenido_e4a.py`, `contenido_e4b.py`, `retos_dibujo.py`) | [CC BY-SA 4.0](LICENCIA-CONTENIDO.txt) | Usarlo y adaptarlo como quieras, mencionando a PyAventura. Lo adaptado se comparte con la misma licencia. |

Copyright © 2026 Emilio ([Emilio-Habitas-dev](https://github.com/Emilio-Habitas-dev)).

NumPy y Pandas (opcionales) tienen sus propias licencias (BSD) y no se incluyen en este
repositorio: la app las descarga si el estudiante las necesita.
