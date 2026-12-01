"""Genera los ZIP que enlaza el sitio, a partir del repositorio.

Uso (desde la raíz del repositorio):  python3 docs/descargas/empaquetar.py

NIMBO_completo.zip  todo lo necesario para conocer, inspeccionar y reproducir NIMBO
                    (con el sitio, sin los propios ZIP, sin claves y sin archivos que genera el programa)
NIMBO_carcasa.zip   solo la carcasa: STL finales, modelo OpenSCAD editable, versiones
                    anteriores y la guía de impresión
"""
import os, zipfile, fnmatch

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SALIDA = os.path.dirname(os.path.abspath(__file__))
FUERA = ["docs/descargas/*.zip", "docs/descargas.json", ".git/*", "*/__pycache__/*", "*.DS_Store", "*clave*.txt",
         "pc/nimbo_datos.csv", "pc/nimbo_ia_log.txt", "pc/resultados_prueba.txt", "*.pyc", "*~"]

def archivos(prefijos=None):
    for base, dirs, nombres in os.walk(RAIZ):
        dirs.sort()
        for n in sorted(nombres):
            rel = os.path.relpath(os.path.join(base, n), RAIZ).replace(os.sep, "/")
            if any(fnmatch.fnmatch(rel, p) for p in FUERA):
                continue
            if prefijos and not any(rel == p or rel.startswith(p) for p in prefijos):
                continue
            yield rel

def zipear(nombre, rels, extra=None):
    ruta = os.path.join(SALIDA, nombre)
    with zipfile.ZipFile(ruta, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for rel in rels:
            z.write(os.path.join(RAIZ, rel), "NIMBO/" + rel)
        for arc, texto in (extra or {}).items():
            z.writestr("NIMBO/" + arc, texto)
    print(f"{nombre}: {os.path.getsize(ruta)/1e6:.1f} MB")

CATEG = [("firmware/final/", "Final", "Firmware 4.6 del Wio Terminal"),
         ("firmware/historial/", "Historial", "Versiones anteriores del firmware"),
         ("carcasa/final/", "Final", "Carcasa: STL para imprimir y modelo OpenSCAD editable"),
         ("carcasa/historial/", "Historial", "Modelos anteriores de la carcasa"),
         ("pc/probar", "Pruebas", "Prueba larga de la IA (58 respuestas)"),
         ("pc/", "Final", "Programa de la computadora y dependencias"),
         ("datos/", "Pruebas", "Registro de uso, eventos de la IA y scripts"),
         ("guias/", "Documentación", "Guías de reproducción"),
         ("fotos/", "Documentación", "Fotos y capturas por etapa"),
         ("docs/", "Sitio", "Sitio web del proyecto"),
         ("", "Documentación", "Documentos generales")]

def inventario(rels):
    filas = []
    for rel in rels:
        cat = next((c, d) for p, c, d in CATEG if rel.startswith(p))
        filas.append(f"| `{rel}` | {cat[0]} | {cat[1]} | {os.path.getsize(os.path.join(RAIZ, rel)) / 1024:.0f} KB |")
    return ("# Inventario del paquete NIMBO\n\n"
            "Generado por `docs/descargas/empaquetar.py`. Lo **final** es lo necesario para reproducir NIMBO; "
            "el **historial** son versiones anteriores. No incluye claves de API ni archivos que genera el programa al usarse. "
            "El material se puede consultar y descargar, pero todavía no tiene una licencia de reutilización.\n\n"
            f"{len(rels)} archivos, sin contar este inventario.\n\n"
            "| Archivo | Tipo | Qué es | Tamaño |\n|---|---|---|---|\n" + "\n".join(filas) + "\n")

rels = [r for r in archivos() if r != "INVENTARIO.md"]
open(os.path.join(RAIZ, "INVENTARIO.md"), "w", encoding="utf-8").write(inventario(rels))
zipear("NIMBO_completo.zip", rels + ["INVENTARIO.md"])
zipear("NIMBO_carcasa.zip", list(archivos(["carcasa/", "guias/03_carcasa.md", "fotos/05_modelo_carcasa/render_stl_v4.png"])), {
    "LEEME.md": "# NIMBO: carcasa\n\n"
    "- `carcasa/final/`: FRENTE.stl, TRASERO.stl y BOTONES.stl, ya orientados para imprimir, "
    "y `nimbo_carcasa_v4.scad`, el modelo paramétrico editable en OpenSCAD del que salieron.\n"
    "- `carcasa/historial/`: modelos v1 a v3.\n"
    "- `guias/03_carcasa.md`: cómo editar, exportar, imprimir y armar.\n\n"
    "El proyecto completo (firmware, programa, bitácora y datos) está en NIMBO_completo.zip.\n"})
