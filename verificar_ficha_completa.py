"""Verificador integral de la ficha funcional de SIGRA."""

import re
import sys
from pathlib import Path

from ficha_datos import RUTA, cargar
from verificar_ficha import verificar

REVISION = Path("docs/revision_alcance.md")
MIN_HITOS = 3
MAX_HITOS = 6


def verificar_pendientes(ficha):
    errores = []

    for numero in (4, 5):
        texto = ficha[f"texto{numero}"]

        if not texto:
            errores.append(f"Falta la seccion {numero}")

        if "[PENDIENTE" in texto or "[COMPLETAR" in texto:
            errores.append(
                f"La seccion {numero} todavia tiene marcas"
            )

    return errores


def verificar_criterios(ficha):
    errores = []
    avisos = []

    existentes = set(ficha["rf"]) | set(ficha["rnf"])
    criterios = ficha["criterios"]

    if not criterios:
        errores.append("La seccion 4 no tiene criterios")

    escritos = len(re.findall(
        r"(?m)^- CA", ficha["texto4"]
    ))

    if escritos != len(criterios):
        errores.append("Hay criterios con formato incorrecto")

    cubiertos = set()

    for c in criterios:
        if not c["cubre"]:
            errores.append(f"{c['id']} no indica que cubre")

        for rid in c["cubre"]:
            if rid not in existentes:
                errores.append(
                    f"{c['id']} cubre {rid}, que no existe"
                )

        cubiertos.update(c["cubre"])

        if not re.search(r'\d|"', c["texto"]):
            avisos.append(
                f"{c['id']} no tiene ningun dato concreto"
            )

    exigidos = (
        set(ficha["cajones"]["Imprescindible"])
        | set(ficha["rnf"])
    )

    for rid in sorted(exigidos - cubiertos):
        errores.append(
            f"{rid} no tiene criterio de aceptacion"
        )

    ids = [c["id"] for c in criterios]

    if len(ids) != len(set(ids)):
        errores.append("Hay criterios duplicados")

    return errores, avisos


def verificar_plan(ficha):
    errores = []

    hitos = ficha["hitos"]
    ids_ca = {c["id"] for c in ficha["criterios"]}
    existentes = set(ficha["rf"]) | set(ficha["rnf"])

    escritos = len(re.findall(
        r"(?m)^- H\d", ficha["texto5"]
    ))

    if escritos != len(hitos):
        errores.append("Hay hitos con formato incorrecto")

    if not MIN_HITOS <= len(hitos) <= MAX_HITOS:
        errores.append("Se requieren entre 3 y 6 hitos")

    disponibles = ficha["disponibles"]
    margen = ficha["margen"]

    if disponibles is None or margen is None:
        errores.append("Faltan horas disponibles o margen")
    else:
        tope = disponibles - margen
        total = sum(h["horas"] for h in hitos)

        if total > tope:
            errores.append(
                f"Los hitos suman {total:.1f} h "
                f"y el tope es {tope:.1f} h"
            )

    cubiertos = set()
    probados = set()

    for h in hitos:
        if not h["cubre"]:
            errores.append(f"{h['id']} no indica que cubre")

        if not h["criterios"]:
            errores.append(
                f"{h['id']} no tiene criterio de aceptacion"
            )

        for rid in h["cubre"]:
            if rid not in existentes:
                errores.append(
                    f"{h['id']} cubre {rid}, que no existe"
                )

        for cid in h["criterios"]:
            if cid not in ids_ca:
                errores.append(
                    f"{h['id']} usa {cid}, que no existe"
                )

        cubiertos.update(h["cubre"])
        probados.update(h["criterios"])

    for rid in ficha["cajones"]["Imprescindible"]:
        if rid not in cubiertos:
            errores.append(
                f"{rid} imprescindible sin hito"
            )

    for cid in sorted(ids_ca - probados):
        errores.append(
            f"{cid} no lo comprueba ningun hito"
        )

    return errores


def verificar_revision(ruta=REVISION):
    if not ruta.is_file():
        return [
            f"Falta {ruta}: registra la revision cruzada"
        ]

    texto = ruta.read_text(encoding="utf-8")

    hallazgos = re.findall(
        r"(?m)^- Hallazgo \d+(?: \([^)]*\))?: .+$",
        texto
    )

    decisiones = re.findall(
        r"(?m)^  Decisión: "
        r"(?:aceptado|rechazado|aplazado)\b",
        texto
    )

    errores = []

    if len(hallazgos) < 2:
        errores.append(
            f"Hay {len(hallazgos)} hallazgos y se piden 2"
        )

    if len(decisiones) != len(hallazgos):
        errores.append(
            "Cada hallazgo necesita su linea Decisión:"
        )

    return errores


def main():
    ruta = Path(RUTA)

    if not ruta.is_file():
        sys.exit(f"No existe {RUTA}")

    errores, avisos = verificar(
        ruta.read_text(encoding="utf-8")
    )

    if not errores:
        ficha = cargar()
        errores = verificar_pendientes(ficha)

        if not errores:
            errores, avisos_ca = verificar_criterios(ficha)
            errores += verificar_plan(ficha)
            avisos += avisos_ca

        if not errores:
            errores = verificar_revision()

    for aviso in avisos:
        print("AVISO:", aviso)

    for error in errores:
        print("ERROR:", error)

    if errores:
        print(f"\n{len(errores)} problema(s) por resolver")
        sys.exit(1)

    print(
        "Ficha verificada: "
        "las cinco secciones son coherentes"
    )


if __name__ == "__main__":
    main()
