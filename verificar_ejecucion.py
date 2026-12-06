"""Verificador de ejecucion completa - SIGRA."""

import sys

from escenarios import ejecutar_escenarios

from verificar_compose_dinamico import (
    comprobar_salud,
    comprobar_red,
    comprobar_http,
    comprobar_seguridad,
    comprobar_imagenes
)


def comprobar_escenarios():

    resultados = ejecutar_escenarios()

    for r in resultados:

        estado = "PASA" if r["cumple"] else "FALLA"

        print(
            " ", estado,
            r["id"],
            r["descripcion"]
        )

    aprobados = sum(
        r["cumple"] for r in resultados
    )

    print(
        f"  Escenarios: {aprobados} de "
        f"{len(resultados)} cumplidos"
    )

    return (
        bool(resultados)
        and aprobados == len(resultados)
    )


def seguridad():

    return (
        comprobar_seguridad()
        and comprobar_imagenes()
    )


COMPROBACIONES = [
    ("EJ-1", "servicios saludables", comprobar_salud),
    ("EJ-2", "comunicacion interna", comprobar_red),
    ("EJ-3", "escenarios funcionales", comprobar_escenarios),
    ("EJ-4", "contratos HTTP", comprobar_http),
    ("EJ-5", "seguridad y secretos", seguridad)
]


def ejecutar():

    aprobadas = 0

    print("VERIFICADOR DE EJECUCION COMPLETA")
    print("-" * 60)

    for identificador, descripcion, prueba in COMPROBACIONES:

        try:
            ok = bool(prueba())

        except Exception as error:
            print("  Error:", type(error).__name__)
            ok = False

        estado = "PASA" if ok else "FALLA"

        print(
            f"{estado:5} {identificador} "
            f"{descripcion}"
        )

        aprobadas += int(ok)

    total = len(COMPROBACIONES)

    print("-" * 60)

    print(
        f"{aprobadas} de {total} "
        "comprobaciones cumplidas"
    )

    return aprobadas == total


if __name__ == "__main__":

    sys.exit(0 if ejecutar() else 1)
