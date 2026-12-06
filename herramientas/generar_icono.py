"""Genera assets/icono.png: el ícono de la app, hecho con el pixel art del personaje
«Serpiente Py» (16 × 16) agrandado sin suavizar.
Uso:  python3 herramientas/generar_icono.py
"""
import struct
import sys
import zlib
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
from pyaventura.personajes import BASE, PERSONAJES  # noqa: E402

ESCALA = 16   # 16 × 16 píxeles → 256 × 256


def _rgba(color):
    return bytes(int(color[i:i + 2], 16) for i in (1, 3, 5)) + b"\xff"


def main():
    pj = PERSONAJES["serpiente"]
    paleta = {**BASE, **pj["paleta"]}
    filas = []
    for linea in pj["pixeles"]:
        fila = b"".join((b"\x00\x00\x00\x00" if c == "." else _rgba(paleta[c])) * ESCALA for c in linea)
        filas += [b"\x00" + fila] * ESCALA
    lado = 16 * ESCALA

    def chunk(tipo, datos):
        return struct.pack(">I", len(datos)) + tipo + datos + struct.pack(">I", zlib.crc32(tipo + datos))

    png = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", lado, lado, 8, 6, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(b"".join(filas), 9)) + chunk(b"IEND", b""))
    destino = RAIZ / "assets" / "icono.png"
    destino.write_bytes(png)
    print("Listo:", destino)


if __name__ == "__main__":
    main()
