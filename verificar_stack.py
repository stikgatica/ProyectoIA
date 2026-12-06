"""Verificador integral del despliegue SIGRA - CORE 38."""

import subprocess
import sys

from verificar_compose_dinamico import (
    comprobar_salud,
    comprobar_red,
    comprobar_e2e,
    comprobar_http,
    comprobar_seguridad,
    comprobar_imagenes
)


def docker(*args):

    return subprocess.run(
        ["docker", "compose", *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=300
    )


def arrancar():

    if docker("config", "--quiet").returncode != 0:
        return False

    r = docker(
        "up", "-d", "--build",
        "--wait", "--wait-timeout", "90"
    )

    return r.returncode == 0


def seguridad():

    return (
        comprobar_seguridad()
        and comprobar_imagenes()
    )


def apagar():

    r = docker("down")

    if r.returncode != 0:
        return False

    r = docker("ps", "-a", "-q")

    return (
        r.returncode == 0
        and not r.stdout.strip()
    )


def ejecutar():

    reglas = [
        ("ST-1", "configuracion y arranque", arrancar),
        ("ST-2", "servicios saludables", comprobar_salud),
        ("ST-3", "comunicacion interna", comprobar_red),
        ("ST-4", "consulta integrada E2E", comprobar_e2e),
        ("ST-5", "contratos HTTP", comprobar_http),
        ("ST-6", "seguridad de servicios e imagenes", seguridad)
    ]

    aprobadas = 0

    print("VERIFICADOR INTEGRAL DEL STACK SIGRA")
    print("-" * 60)

    try:

        for id_, descripcion, prueba in reglas:

            try:
                ok = bool(prueba())

            except Exception as error:
                print("  Error:", type(error).__name__)
                ok = False

            estado = "PASA" if ok else "FALLA"

            print(f"{estado:5} {id_} {descripcion}")

            aprobadas += int(ok)

    finally:

        try:
            ok = apagar()

        except Exception:
            ok = False

        estado = "PASA" if ok else "FALLA"

        print(f"{estado:5} ST-7 apagado limpio")

        aprobadas += int(ok)

    print("-" * 60)
    print(f"{aprobadas} de 7 comprobaciones cumplidas")

    return aprobadas == 7


if __name__ == "__main__":

    sys.exit(0 if ejecutar() else 1)
