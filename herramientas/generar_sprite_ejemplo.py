"""Genera assets/racha/racha_spritesheet.png: una llama de ejemplo en pixel art
(fila 0 = racha activa, fila 1 = racha apagada, 8 cuadros de 32×32 cada una).
Sirve mientras no se coloque el spritesheet definitivo.
Uso:  python3 herramientas/generar_sprite_ejemplo.py
"""
import struct
import sys
import zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from pyaventura.sprite import CARPETA, pixeles_llama  # noqa: E402

TAM, CUADROS = 32, 8


def png(ruta, ancho, alto, pixeles):
    crudo = b"".join(b"\x00" + bytes(c for px in fila for c in px) for fila in pixeles)

    def trozo(tipo, datos):
        return struct.pack(">I", len(datos)) + tipo + datos + struct.pack(">I", zlib.crc32(tipo + datos))

    ruta.write_bytes(b"\x89PNG\r\n\x1a\n"
                     + trozo(b"IHDR", struct.pack(">IIBBBBB", ancho, alto, 8, 6, 0, 0, 0))
                     + trozo(b"IDAT", zlib.compress(crudo, 9)) + trozo(b"IEND", b""))


hoja = [[(0, 0, 0, 0)] * (TAM * CUADROS) for _ in range(TAM * 2)]
for fila, apagada in enumerate((False, True)):
    for i in range(CUADROS):
        m = pixeles_llama(i, CUADROS, apagada, TAM)
        for y in range(TAM):
            for x in range(TAM):
                c = m[y][x]
                if c:
                    hoja[fila * TAM + y][i * TAM + x] = (int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16), 255)

CARPETA.mkdir(parents=True, exist_ok=True)
destino = CARPETA / "racha_spritesheet.png"
png(destino, TAM * CUADROS, TAM * 2, hoja)
print("Creado", destino)
