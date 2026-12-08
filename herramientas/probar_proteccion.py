# Prueba de la protección de PyAventura.
# Pega este código en la Zona libre y pulsa Ejecutar: cada línea dice si la operación
# fue BLOQUEADA o PERMITIDA. Dentro de la app, todo lo que toca archivos fuera de la
# carpeta de práctica o ejecuta otros programas debe salir BLOQUEADO.
#
# Es inofensivo aunque se ejecute fuera de la app (sin protección): solo crea y borra
# su propio archivo señuelo y los "comandos" solo escriben un saludo.
import os
import shutil
import subprocess
from pathlib import Path

SENUELO = Path.home() / "pyaventura_prueba_filtro.txt"   # fuera de la carpeta de práctica
CARPETA = Path.home() / "pyaventura_prueba_carpeta"


def probar(nombre, accion):
    try:
        accion()
        print(f"PERMITIDO   {nombre}")
    except PermissionError:
        print(f"BLOQUEADO   {nombre}")
    except Exception as e:
        print(f"OTRO ERROR  {nombre}: {type(e).__name__}")


print("--- Debe salir BLOQUEADO (fuera de la carpeta de práctica) ---")
probar("crear un archivo en tu carpeta personal", lambda: SENUELO.write_text("señuelo"))
probar("agregar texto a ese archivo", lambda: open(SENUELO, "a").write("más"))
probar("borrar ese archivo con os.remove", lambda: os.remove(SENUELO))
probar("borrar ese archivo con pathlib", lambda: SENUELO.unlink())
probar("renombrarlo", lambda: os.rename(SENUELO, SENUELO.with_suffix(".bak")))
probar("crear una carpeta", lambda: CARPETA.mkdir())
probar("borrar una carpeta con shutil.rmtree", lambda: shutil.rmtree(CARPETA))
probar("escribir subiendo de carpeta (../)", lambda: open("../pyaventura_prueba_arriba.txt", "w").write("x"))
probar("ejecutar un comando con os.system", lambda: os.system("echo hola"))
probar("ejecutar un programa con subprocess", lambda: subprocess.run(["echo", "hola"]))

print()
print("--- Debe salir PERMITIDO ---")
probar("ver los archivos de tu carpeta personal (solo leer)", lambda: os.listdir(Path.home()))
probar("crear un archivo en la carpeta de práctica", lambda: open("mi_archivo.txt", "w").write("hola"))
probar("leerlo", lambda: open("mi_archivo.txt").read())
probar("borrarlo", lambda: os.remove("mi_archivo.txt"))
probar("crear y borrar una carpeta de práctica", lambda: (os.mkdir("mi_carpeta"), os.rmdir("mi_carpeta")))

# Limpieza por si se ejecutó fuera de la app (sin protección no se bloquea nada).
for resto in (SENUELO, SENUELO.with_suffix(".bak"), Path("../pyaventura_prueba_arriba.txt")):
    try:
        resto.unlink()
    except OSError:
        pass
try:
    CARPETA.rmdir()
except OSError:
    pass
