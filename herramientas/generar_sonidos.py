"""Genera los efectos de sonido de PyAventura (WAV) con síntesis en Python puro.

Se crean aquí en vez de descargarse: así no hay licencias ni riesgos, pesan
pocos KB y el formato WAV se reproduce en Windows, Linux y macOS sin instalar
nada. Si quieres otros sonidos, reemplaza los archivos de assets/sonidos/ por
WAV con el mismo nombre.

Uso:  python3 herramientas/generar_sonidos.py
"""
import math
import random
import struct
import sys
import wave
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from pyaventura.config import ASSETS  # noqa: E402

TASA = 22050  # muestras por segundo (suficiente y liviano)
DESTINO = ASSETS / "sonidos"


def nota(n):
    """Frecuencia de una nota: nota("C5"), nota("A4")..."""
    nombres = {"C": -9, "D": -7, "E": -5, "F": -4, "G": -2, "A": 0, "B": 2}
    semitonos = nombres[n[0]] + (1 if "#" in n else 0) + (int(n[-1]) - 4) * 12
    return 440.0 * 2 ** (semitonos / 12)


def lienzo(segundos):
    return [0.0] * int(TASA * segundos)


def campana(buf, inicio, freq, dur, vol, caida=6.0, armonicos=((1, 1.0), (2, 0.35), (3, 0.12), (4.2, 0.05))):
    """Tono tipo campanita: ataque rápido y caída exponencial."""
    i0 = int(inicio * TASA)
    n = int(dur * TASA)
    ataque = int(0.004 * TASA)
    for i in range(n):
        if i0 + i >= len(buf):
            break
        t = i / TASA
        env = math.exp(-caida * t) * (min(1.0, i / ataque) if ataque else 1)
        muestra = sum(a * math.sin(2 * math.pi * freq * k * t) for k, a in armonicos)
        buf[i0 + i] += vol * env * muestra


def toc(buf, inicio, vol):
    """Clic suave de madera: tono corto que baja de 1400 a 700 Hz."""
    i0 = int(inicio * TASA)
    n = int(0.03 * TASA)
    fase = 0.0
    for i in range(n):
        t = i / TASA
        freq = 700 + 700 * math.exp(-t * 180)
        fase += 2 * math.pi * freq / TASA
        buf[i0 + i] += vol * math.exp(-t * 160) * math.sin(fase)


def suave(buf, inicio, freq, dur, vol):
    """Nota grave y redonda (para «incorrecto»): sin agudos que molesten."""
    i0 = int(inicio * TASA)
    n = int(dur * TASA)
    for i in range(n):
        if i0 + i >= len(buf):
            break
        t = i / TASA
        env = min(1.0, t / 0.015) * math.exp(-5.5 * t)
        buf[i0 + i] += vol * env * (math.sin(2 * math.pi * freq * t) + 0.25 * math.sin(4 * math.pi * freq * t))


def guardar(nombre, buf, pico=0.6):
    maximo = max(abs(x) for x in buf) or 1.0
    escala = pico / maximo
    # pequeño fundido al final para evitar chasquidos
    fin = int(0.01 * TASA)
    for i in range(fin):
        buf[-1 - i] *= i / fin
    DESTINO.mkdir(parents=True, exist_ok=True)
    with wave.open(str(DESTINO / f"{nombre}.wav"), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(TASA)
        w.writeframes(b"".join(struct.pack("<h", int(max(-1, min(1, x * escala)) * 32767)) for x in buf))
    print(f"  {nombre}.wav  ({len(buf) / TASA:.2f} s)")


def main():
    random.seed(7)
    print("Generando sonidos en", DESTINO)

    b = lienzo(0.05)                       # clic: muy corto y bajito
    toc(b, 0, 1.0)
    guardar("clic", b, pico=0.22)

    b = lienzo(0.45)                       # correcto: dos campanitas que suben
    campana(b, 0.00, nota("E6"), 0.45, 0.8, caida=9)
    campana(b, 0.08, nota("A6"), 0.37, 1.0, caida=8)
    guardar("correcto", b, pico=0.42)

    b = lienzo(0.45)                       # incorrecto: dos notas graves que bajan, sin regaño
    suave(b, 0.00, nota("D4"), 0.25, 1.0)
    suave(b, 0.13, nota("A3"), 0.32, 1.0)
    guardar("incorrecto", b, pico=0.32)

    b = lienzo(1.6)                        # celebración: arpegio + acorde con destellos
    arpegio = ["C5", "E5", "G5", "C6"]
    for k, n in enumerate(arpegio):
        campana(b, k * 0.085, nota(n), 0.5, 0.75, caida=7)
    t_acorde = len(arpegio) * 0.085
    for n, v in (("C6", 0.8), ("E6", 0.65), ("G6", 0.6), ("C5", 0.5)):
        campana(b, t_acorde, nota(n), 1.25, v, caida=2.6)
    for k in range(6):                     # destellos agudos al azar
        campana(b, t_acorde + 0.1 + k * 0.11, nota(random.choice(["E7", "G7", "C7", "A6"])), 0.3,
                0.22, caida=12, armonicos=((1, 1.0), (2, 0.2)))
    guardar("celebracion", b, pico=0.5)

    b = lienzo(0.7)                        # logro / subir de nivel: brillo corto
    for k, n in enumerate(["G6", "C7", "E7", "G7"]):
        campana(b, k * 0.06, nota(n), 0.45, 0.6, caida=8, armonicos=((1, 1.0), (2, 0.25)))
    guardar("logro", b, pico=0.38)


if __name__ == "__main__":
    main()
