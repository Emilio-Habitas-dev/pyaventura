"""Genera certificados en PDF escritos a mano (sin dependencias externas).
Usa las fuentes estándar Helvetica que traen todos los lectores de PDF."""
import hashlib
import math
from datetime import date

from .config import APP_NOMBRE, CERTIFICADOS

# Anchos de Helvetica / Helvetica-Bold (unidades de 1/1000), caracteres 32..126.
_ANCHO_NORMAL = [278, 278, 355, 556, 556, 889, 667, 191, 333, 333, 389, 584, 278, 333, 278, 278,
                 556, 556, 556, 556, 556, 556, 556, 556, 556, 556, 278, 278, 584, 584, 584, 556,
                 1015, 667, 667, 722, 722, 667, 611, 778, 722, 278, 500, 667, 556, 833, 722, 778,
                 667, 778, 722, 667, 611, 722, 667, 944, 667, 667, 611, 278, 278, 278, 469, 556,
                 333, 556, 556, 500, 556, 556, 278, 556, 556, 222, 222, 500, 222, 833, 556, 556,
                 556, 556, 333, 500, 278, 556, 500, 722, 500, 500, 500, 334, 260, 334, 584]
_ANCHO_NEGRITA = [278, 333, 474, 556, 556, 889, 722, 238, 333, 333, 389, 584, 278, 333, 278, 278,
                  556, 556, 556, 556, 556, 556, 556, 556, 556, 556, 333, 333, 584, 584, 584, 611,
                  975, 722, 722, 722, 722, 667, 611, 778, 722, 278, 556, 722, 611, 833, 722, 778,
                  667, 778, 722, 667, 611, 722, 667, 944, 667, 667, 611, 333, 278, 333, 584, 556,
                  333, 556, 611, 556, 611, 556, 333, 611, 611, 278, 278, 556, 278, 889, 611, 611,
                  611, 611, 389, 556, 333, 611, 556, 778, 556, 556, 500, 389, 280, 389, 584]
_BASE = str.maketrans("áéíóúÁÉÍÓÚñÑüÜ¡¿·™", "aeiouAEIOUnNuU!?.M")

ANCHO, ALTO = 842, 595  # A4 horizontal


def _ancho_texto(texto, tam, negrita):
    tabla = _ANCHO_NEGRITA if negrita else _ANCHO_NORMAL
    total = 0
    for ch in texto.translate(_BASE):
        o = ord(ch)
        total += tabla[o - 32] if 32 <= o <= 126 else 556
    return total * tam / 1000


def _pdf_texto(texto):
    datos = texto.encode("cp1252", "replace")
    return datos.replace(b"\\", b"\\\\").replace(b"(", b"\\(").replace(b")", b"\\)")


def _rgb(hex_):
    hex_ = hex_.lstrip("#")
    return " ".join(f"{int(hex_[i:i + 2], 16) / 255:.3f}" for i in (0, 2, 4))


class _Lienzo:
    def __init__(self):
        self.ops = []

    def color(self, hex_, relleno=True):
        self.ops.append(f"{_rgb(hex_)} {'rg' if relleno else 'RG'}".encode())

    def rect(self, x, y, w, h, relleno=True, grosor=1):
        if not relleno:
            self.ops.append(f"{grosor} w".encode())
        self.ops.append(f"{x:.1f} {y:.1f} {w:.1f} {h:.1f} re {'f' if relleno else 'S'}".encode())

    def poligono(self, puntos):
        cmds = [f"{puntos[0][0]:.1f} {puntos[0][1]:.1f} m"]
        cmds += [f"{x:.1f} {y:.1f} l" for x, y in puntos[1:]]
        self.ops.append((" ".join(cmds) + " h f").encode())

    def circulo(self, cx, cy, r):
        k = 0.5523 * r
        self.ops.append((
            f"{cx + r:.1f} {cy:.1f} m "
            f"{cx + r:.1f} {cy + k:.1f} {cx + k:.1f} {cy + r:.1f} {cx:.1f} {cy + r:.1f} c "
            f"{cx - k:.1f} {cy + r:.1f} {cx - r:.1f} {cy + k:.1f} {cx - r:.1f} {cy:.1f} c "
            f"{cx - r:.1f} {cy - k:.1f} {cx - k:.1f} {cy - r:.1f} {cx:.1f} {cy - r:.1f} c "
            f"{cx + k:.1f} {cy - r:.1f} {cx + r:.1f} {cy - k:.1f} {cx + r:.1f} {cy:.1f} c f").encode())

    def linea(self, x1, y1, x2, y2, grosor=1):
        self.ops.append(f"{grosor} w {x1:.1f} {y1:.1f} m {x2:.1f} {y2:.1f} l S".encode())

    def texto(self, x, y, texto, tam, fuente="F1", centrado=False):
        if centrado:
            x -= _ancho_texto(texto, tam, fuente == "F2") / 2
        self.ops.append(b"BT /" + fuente.encode() + f" {tam} Tf {x:.1f} {y:.1f} Td (".encode()
                        + _pdf_texto(texto) + b") Tj ET")


def _estrella(cx, cy, r_ext, r_int, puntas=5):
    pts = []
    for i in range(puntas * 2):
        r = r_ext if i % 2 == 0 else r_int
        a = math.pi / 2 + i * math.pi / puntas
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def _escribir_pdf(ruta, contenido: bytes):
    objetos = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {ANCHO} {ALTO}] /Contents 4 0 R "
        "/Resources << /Font << /F1 5 0 R /F2 6 0 R /F3 7 0 R >> >> >>".encode(),
        b"<< /Length " + str(len(contenido)).encode() + b" >>\nstream\n" + contenido + b"\nendstream",
    ]
    for nombre in ("Helvetica", "Helvetica-Bold", "Helvetica-Oblique"):
        objetos.append(f"<< /Type /Font /Subtype /Type1 /BaseFont /{nombre} "
                       "/Encoding /WinAnsiEncoding >>".encode())
    salida = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
    posiciones = []
    for i, obj in enumerate(objetos, 1):
        posiciones.append(len(salida))
        salida += f"{i} 0 obj\n".encode() + obj + b"\nendobj\n"
    inicio_xref = len(salida)
    salida += f"xref\n0 {len(objetos) + 1}\n0000000000 65535 f \n".encode()
    for pos in posiciones:
        salida += f"{pos:010d} 00000 n \n".encode()
    salida += (f"trailer\n<< /Size {len(objetos) + 1} /Root 1 0 R >>\n"
               f"startxref\n{inicio_xref}\n%%EOF\n").encode()
    ruta.write_bytes(bytes(salida))


def codigo_certificado(perfil_id, etapa_id, fecha):
    h = hashlib.sha1(f"{perfil_id}|{etapa_id}|{fecha}".encode()).hexdigest().upper()
    return f"PYA-{h[:4]}-{h[4:8]}"


def generar(perfil, etapa, nota):
    """Crea el DIPLOMA de una etapa (en PDF) y devuelve el registro que se guarda
    en el perfil. `nota` es el promedio de los proyectos finales de la etapa."""
    fecha = date.today().isoformat()
    codigo = codigo_certificado(perfil["id"], etapa["id"], fecha)
    color = etapa["color"]
    nivel = etapa["nivel"]
    L = _Lienzo()
    cx = ANCHO / 2

    # Fondo y marcos
    L.color("#FFFDF7"); L.rect(0, 0, ANCHO, ALTO)
    L.color(color, relleno=False); L.rect(18, 18, ANCHO - 36, ALTO - 36, relleno=False, grosor=10)
    L.color("#E3B341", relleno=False); L.rect(36, 36, ANCHO - 72, ALTO - 72, relleno=False, grosor=1.5)
    # Esquinas decorativas
    L.color(color)
    for x, y, dx, dy in ((23, 23, 1, 1), (ANCHO - 23, 23, -1, 1), (23, ALTO - 23, 1, -1),
                         (ANCHO - 23, ALTO - 23, -1, -1)):
        L.poligono([(x, y), (x + 70 * dx, y), (x, y + 70 * dy)])

    # Encabezado
    L.color("#1F2340")
    L.texto(cx, ALTO - 95, f"{APP_NOMBRE.upper()} · APRENDE PYTHON JUGANDO", 12, "F2", centrado=True)
    L.color(color)
    L.texto(cx, ALTO - 140, "DIPLOMA", 40, "F2", centrado=True)
    L.color("#E3B341"); L.rect(cx - 120, ALTO - 156, 240, 3)

    L.color("#555A7A")
    L.texto(cx, ALTO - 190, "Se otorga con orgullo a", 14, "F3", centrado=True)
    L.color("#1F2340")
    nombre = perfil["nombre"]
    tam_nombre = 40 if _ancho_texto(nombre, 40, True) < 560 else 28
    L.texto(cx, ALTO - 238, nombre, tam_nombre, "F2", centrado=True)
    L.color("#C9CCE0", relleno=False); L.linea(cx - 220, ALTO - 252, cx + 220, ALTO - 252, 1)

    L.color("#3A3F60")
    L.texto(cx, ALTO - 282, f"por completar la Etapa {etapa['numero']}: {etapa['titulo']}", 15,
            centrado=True)
    L.texto(cx, ALTO - 302, f"({etapa['descripcion']})", 11, "F3", centrado=True)

    # Nivel
    texto_nivel = f"Nivel alcanzado: {nivel['nombre']}"
    tam = 18
    while tam > 11 and _ancho_texto(texto_nivel, tam, True) > ANCHO - 200:
        tam -= 1  # textos largos: letra un poco más chica
    ancho_franja = max(460, _ancho_texto(texto_nivel, tam, True) + 50)
    L.color(color); L.rect(cx - ancho_franja / 2, ALTO - 365, ancho_franja, 44)
    L.color("#FFFFFF")
    L.texto(cx, ALTO - 349, texto_nivel, tam, "F2", centrado=True)
    L.color("#3A3F60")
    L.texto(cx, ALTO - 388, f"Referencia internacional: {nivel['referencia']}", 11, centrado=True)
    L.texto(cx, ALTO - 404, f"{nivel['avance']}  ·  Promedio de los proyectos finales: {round(nota * 100)} %",
            11, centrado=True)

    # Medalla
    mx, my = 140, 140
    L.color("#E3B341"); L.circulo(mx, my, 46)
    L.color(color); L.circulo(mx, my, 38)
    L.color("#FFFFFF"); L.poligono(_estrella(mx, my, 26, 11))
    L.color(color)
    L.poligono([(mx - 30, my - 40), (mx - 12, my - 44), (mx - 30, my - 90), (mx - 40, my - 74), (mx - 52, my - 80)])
    L.poligono([(mx + 30, my - 40), (mx + 12, my - 44), (mx + 30, my - 90), (mx + 40, my - 74), (mx + 52, my - 80)])

    # Fecha (centrada)
    L.color("#1F2340"); L.color("#9DA2BD", relleno=False)
    L.linea(cx - 80, 128, cx + 80, 128, 1)
    L.texto(cx, 134, fecha, 12, "F2", centrado=True)
    L.texto(cx, 110, "Fecha", 11, centrado=True)

    L.color("#80859F")
    L.texto(cx, 76, f"Código de verificación: {codigo}", 9, centrado=True)
    L.texto(cx, 62, "Certificado educativo de PyAventura. Indica el avance respecto a los temarios PCEP™, PCED™, PCAP™ y PCPP1™",
            7.5, "F3", centrado=True)
    L.texto(cx, 52, "del Python Institute y no reemplaza su certificación oficial.", 7.5, "F3", centrado=True)

    nombre_archivo = f"{perfil['nombre']}_etapa{etapa['numero']}".replace(" ", "_")
    nombre_archivo = "".join(ch for ch in nombre_archivo if ch.isalnum() or ch in "_-")
    ruta = CERTIFICADOS / f"Certificado_{nombre_archivo}_{perfil['id'][:4]}.pdf"
    _escribir_pdf(ruta, b"\n".join(L.ops))
    return {"archivo": str(ruta), "codigo": codigo, "fecha": fecha, "nota": nota,
            "nivel": nivel["nombre"], "etapa": etapa["numero"]}
