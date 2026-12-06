"""Comprueba que todo el contenido educativo sea correcto:
- cada `programa` pasa sus pruebas con su solución,
- cada pregunta `es_salida` tiene como respuesta lo que el código imprime,
- cada parte de los proyectos finales se resuelve con su solución.
Uso:  python3 herramientas/verificar_contenido.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from pyaventura import librerias  # noqa: E402
from pyaventura.contenido import DESAFIOS, SECCIONES  # noqa: E402
from pyaventura.ejecutor import comprobar, ejecutar, normalizar  # noqa: E402

# Sin NumPy/Pandas, los ejercicios de las secciones 6 y 7 no se pueden comprobar: se omiten.
CON_LIBRERIAS = librerias.disponibles()


def pasos():
    global omitidos
    for etapa in SECCIONES:
        if etapa.get("librerias") and not CON_LIBRERIAS:
            omitidos += sum(len(l["pasos"]) for l in etapa["lecciones"])
            continue
        for lec in etapa["lecciones"]:
            for i, p in enumerate(lec["pasos"]):
                yield f"{lec['id']}#{i}", p
        for i, p in enumerate(etapa["examen"]):
            yield f"{etapa['id']}-examen#{i + 1}", p
        for i, p in enumerate(etapa["relampago"]):
            yield f"{etapa['id']}-relampago#{i + 1}", p
        for i, p in enumerate(etapa["proyecto"]["hitos"]):
            yield f"{etapa['id']}-proyecto#{i + 1}", p
    for d in DESAFIOS:
        if SECCIONES[d["etapa"] - 1].get("librerias") and not CON_LIBRERIAS:
            omitidos += 1
            continue
        yield f"desafío {d['id']}", d


omitidos = 0
fallos = 0
total = 0
for nombre, p in pasos():
    if p["tipo"] == "programa":
        total += 1
        r = comprobar(p, p["solucion"])
        if not r.ok:
            fallos += 1
            print(f"✗ {nombre}: la solución no pasa\n{r.mensaje}\n")
        if p["inicial"] and not p["solucion"].startswith(p["inicial"].strip()):
            print(f"! {nombre}: la solución no empieza con el código inicial")
    elif p["tipo"] == "dibujo":
        from pyaventura.tortuga import dibujar as _dib
        for entrada in p["entradas"]:
            total += 1
            r, d = _dib(p["solucion"], entrada)
            if not r.ok or not d["ops"]:
                fallos += 1
                print(f"✗ {nombre}: el dibujo no funciona: {r.mensaje_error()}")
    elif p.get("es_salida"):
        total += 1
        salida = normalizar(ejecutar(p.get("oculto", "") + p["codigo"], p.get("entrada", "")).salida)
        esperado = p["opciones"][p["correcta"]] if p["tipo"] == "opcion" else p["respuestas"][0]
        if salida != normalizar(esperado):
            fallos += 1
            print(f"✗ {nombre}: imprime {salida!r} pero la respuesta es {esperado!r}")
    elif p["tipo"] == "info" and p["codigo"] and nombre != "e5l5#0":
        r = ejecutar(p["codigo"], p.get("entrada", ""))
        if not r.ok:
            fallos += 1
            print(f"✗ {nombre}: el ejemplo da error: {r.mensaje_error()}")

# Retos de dibujo: la solución dibuja algo y coincide consigo misma.
from pyaventura.retos_dibujo import RETOS  # noqa: E402
from pyaventura.tortuga import PARECIDO_MINIMO, dibujar, similitud  # noqa: E402

for r in RETOS:
    for entrada in r["entradas"]:
        total += 1
        res, dib = dibujar(r["solucion"], entrada)
        if not res.ok or not dib["ops"] or similitud(dib, dib) < PARECIDO_MINIMO:
            fallos += 1
            print(f"✗ dibujo {r['id']}: {res.mensaje_error() or 'no dibuja nada'}")

lecciones = sum(len(e["lecciones"]) for e in SECCIONES)
print(f"\n{len(SECCIONES)} secciones, {lecciones} lecciones. Verificados {total} ejercicios: {fallos} con fallos.")
if omitidos:
    print("Sin comprobar: las secciones 6 y 7 y sus desafíos, porque NumPy y Pandas no están instalados.\n"
          "Instálalas desde la app (al entrar a la Sección 6) y vuelve a ejecutar este verificador.")
sys.exit(1 if fallos else 0)
