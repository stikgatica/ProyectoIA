"""Verificador de las primeras tres secciones de SIGRA."""

import re
from pathlib import Path

RUTA = Path("docs/ficha_diseno_funcional.md")


def verificar(texto):
    errores = []
    avisos = []

    patron = (
        r"(?ms)^## (\d+)\. [^\n]+\n"
        r"(.*?)(?=^## \d+\. |\Z)"
    )

    secciones = {
        int(numero): contenido.strip()
        for numero, contenido in re.findall(patron, texto)
    }

    for numero in (1, 2, 3):
        if not secciones.get(numero):
            errores.append(f"Falta la seccion {numero}")

    if errores:
        return errores, avisos

    for numero in (1, 2, 3):
        if any(
            marca in secciones[numero]
            for marca in ("[PENDIENTE", "[COMPLETAR")
        ):
            errores.append(
                f"La seccion {numero} tiene marcas pendientes"
            )

    requisitos = secciones[2]

    rf = re.findall(
        r"(?m)^- (RF-\d{2}): .+$", requisitos
    )

    rnf = re.findall(
        r"(?m)^- (RNF-\d{2}): .+$", requisitos
    )

    if not rf:
        errores.append("No hay requisitos funcionales")

    if not rnf:
        errores.append("No hay requisitos no funcionales")

    if len(rf) != len(set(rf)):
        errores.append("Hay requisitos RF duplicados")

    if len(rnf) != len(set(rnf)):
        errores.append("Hay requisitos RNF duplicados")

    clasificados = []

    for categoria in (
        "Imprescindible",
        "Deseable",
        "Fuera de alcance"
    ):
        linea = re.search(
            rf"(?m)^- {categoria}: (.+)$",
            requisitos
        )

        if not linea:
            errores.append(f"Falta categoria: {categoria}")
            continue

        clasificados.extend(
            re.findall(r"RF-\d{2}", linea.group(1))
        )

    for codigo in rf:
        if codigo not in clasificados:
            errores.append(f"{codigo} sin clasificar")

    for codigo in clasificados:
        if codigo not in rf:
            errores.append(f"{codigo} no existe")

    if len(clasificados) != len(set(clasificados)):
        errores.append("Hay requisitos en varias categorias")

    diagrama = re.search(
        r"([\w-]+\.png)", secciones[3]
    )

    if not diagrama:
        errores.append("Falta referencia al diagrama PNG")
    else:
        ruta_diagrama = RUTA.parent / diagrama.group(1)

        if not ruta_diagrama.is_file():
            errores.append("No existe el diagrama PNG")
        elif not ruta_diagrama.read_bytes().startswith(
            b"\x89PNG\r\n\x1a\n"
        ):
            errores.append("El archivo no es un PNG valido")

    return errores, avisos


if __name__ == "__main__":
    errores, avisos = verificar(
        RUTA.read_text(encoding="utf-8")
    )

    for aviso in avisos:
        print("AVISO:", aviso)

    for error in errores:
        print("ERROR:", error)

    if errores:
        raise SystemExit(1)

    print("Ficha verificada: secciones 1, 2 y 3 correctas")
