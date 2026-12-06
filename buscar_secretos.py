"""Comprobaciones de secretos - CORE 38 SIGRA."""

import argparse
import json
import re
import subprocess
import sys

from pathlib import Path


IMAGENES = [
    "sigra-m3-api:0.1.0",
    "sigra-m3-interfaz:0.1.0"
]

NOMBRE_SECRETO = re.compile(
    r"(?:^|_)(?:KEY|TOKEN|SECRET|PASSWORD)(?:$|_)"
)

CLAVE_GOOGLE = re.compile(
    r"AIza[0-9A-Za-z_-]{35}"
)

TOKEN_GITHUB = re.compile(
    r"gh[pousr]_[A-Za-z0-9]{36,}"
)

ASIGNACION = re.compile(
    r"(?m)^[ \t]*(?:export[ \t]+)?"
    r"([A-Z][A-Z0-9_]*)[ \t]*=[ \t]*"
    r"[\"']?([A-Za-z0-9_./+=-]{12,})[\"']?[ \t]*$"
)

MARCADORES = {
    "",
    "tu_llave_aqui",
    "your_api_key",
    "changeme",
    "placeholder"
}


def ejecutar(*args, entrada=None):

    return subprocess.run(
        list(args),
        input=entrada,
        capture_output=True,
        timeout=120
    )


def leer_variables(ruta):

    variables = {}

    if ruta.is_file():

        for linea in ruta.read_text(
            encoding="utf-8"
        ).splitlines():

            linea = linea.strip()

            if not linea or linea.startswith("#"):
                continue

            if "=" in linea:

                nombre, valor = linea.split("=", 1)

                variables[nombre.strip()] = (
                    valor.strip().strip("\"'")
                )

    return variables


def valores_locales():

    valores = []

    for nombre, valor in leer_variables(
        Path(".env")
    ).items():

        if (
            NOMBRE_SECRETO.search(nombre)
            and valor.lower() not in MARCADORES
            and len(valor) >= 12
        ):
            valores.append(valor)

    ruta = Path(".secrets/sigra_demo_token.txt")

    if ruta.is_file():

        valor = ruta.read_text(
            encoding="utf-8"
        ).strip()

        if valor:
            valores.append(valor)

    return valores


def contiene_secreto(texto):

    if CLAVE_GOOGLE.search(texto):
        return True

    if TOKEN_GITHUB.search(texto):
        return True

    for nombre, valor in ASIGNACION.findall(texto):

        if (
            NOMBRE_SECRETO.search(nombre)
            and valor.lower() not in MARCADORES
        ):
            return True

    return any(
        valor in texto
        for valor in valores_locales()
    )


def archivos_git():

    r = ejecutar("git", "ls-files", "-z")

    if r.returncode != 0:
        raise RuntimeError("No se pudo consultar Git")

    return [
        Path(nombre)
        for nombre in r.stdout.decode("utf-8").split("\0")
        if nombre
    ]


def git_seguro():

    sensibles = [
        ".env",
        "credenciales.json",
        ".secrets/sigra_demo_token.txt"
    ]

    for nombre in sensibles:

        r = ejecutar(
            "git", "check-ignore",
            "--no-index", nombre
        )

        if r.returncode != 0:
            return False

    for ruta in archivos_git():

        if (
            ruta.name == "credenciales.json"
            or ".secrets" in ruta.parts
            or (
                ruta.name.startswith(".env")
                and ruta.name != ".env.example"
            )
        ):
            return False

    return True


def plantilla_segura():

    ruta = Path(".env.example")

    if not ruta.is_file():
        return False

    for nombre, valor in leer_variables(ruta).items():

        if NOMBRE_SECRETO.search(nombre):

            if valor.lower() not in MARCADORES:
                return False

    return not contiene_secreto(
        ruta.read_text(encoding="utf-8")
    )


def repositorio_seguro():

    for ruta in archivos_git():

        if not ruta.is_file():
            continue

        datos = ruta.read_bytes()

        if any(
            valor.encode("utf-8") in datos
            for valor in valores_locales()
        ):
            print("  Revisar archivo:", ruta)
            return False

        try:
            texto = datos.decode("utf-8")
        except UnicodeDecodeError:
            continue

        if contiene_secreto(texto):
            print("  Revisar archivo:", ruta)
            return False

    return True


def configuracion_imagen(imagen):

    r = ejecutar(
        "docker", "image", "inspect", imagen
    )

    if r.returncode != 0:
        return False

    datos = json.loads(r.stdout)[0]

    config = datos.get("Config", {})

    for variable in config.get("Env", []) or []:

        nombre, _, valor = variable.partition("=")

        if (
            NOMBRE_SECRETO.search(nombre)
            and valor
        ):
            return False

    historial = ejecutar(
        "docker", "history", "--no-trunc",
        "--format", "{{.CreatedBy}}", imagen
    )

    return (
        historial.returncode == 0
        and not contiene_secreto(
            json.dumps(config)
        )
        and not contiene_secreto(
            historial.stdout.decode("utf-8")
        )
    )


def contenido_imagen(imagen):

    codigo = """
import json
import sys
from pathlib import Path

valores = json.load(sys.stdin)

sensibles = {
    '.env', '.git', '.venv',
    'credenciales.json', '.secrets',
    'sigra_demo_token.txt'
}

base = Path('/app')

assert base.is_dir()

assert not Path(
    '/run/secrets/sigra_demo_token'
).exists()

for ruta in base.rglob('*'):

    assert ruta.name not in sensibles
    assert not ruta.name.startswith('.env.')

    if ruta.is_file():

        datos = ruta.read_bytes()

        for valor in valores:

            assert valor.encode('utf-8') not in datos
"""

    entrada = json.dumps(
        valores_locales()
    ).encode("utf-8")

    r = ejecutar(
        "docker", "run", "--rm", "-i",
        "--network", "none",
        "--entrypoint", "python",
        imagen, "-c", codigo,
        entrada=entrada
    )

    return r.returncode == 0


def verificar(imagenes):

    reglas = [
        ("SEC-1", "archivos sensibles fuera de Git",
         git_seguro),

        ("SEC-2", "plantilla sin secretos",
         plantilla_segura),

        ("SEC-3", "repositorio sin secretos detectados",
         repositorio_seguro),

        ("SEC-4", "configuracion e historial de imagen",
         lambda: all(
             configuracion_imagen(i) for i in imagenes
         )),

        ("SEC-5", "archivos de aplicacion en imagen",
         lambda: all(
             contenido_imagen(i) for i in imagenes
         ))
    ]

    aprobadas = 0

    print("VERIFICADOR DE SECRETOS - SIGRA")
    print("-" * 60)

    for identificador, descripcion, prueba in reglas:

        try:
            ok = bool(prueba())

        except Exception as error:

            print("  Error:", type(error).__name__)
            ok = False

        estado = "PASA" if ok else "FALLA"

        print(f"{estado:5} {identificador} {descripcion}")

        aprobadas += int(ok)

    print("-" * 60)

    print(f"{aprobadas} de 5 comprobaciones cumplidas")

    return aprobadas == 5


if __name__ == "__main__":

    parser = argparse.ArgumentParser()

    parser.add_argument("imagen", nargs="?")

    args = parser.parse_args()

    imagenes = (
        [args.imagen] if args.imagen else IMAGENES
    )

    sys.exit(0 if verificar(imagenes) else 1)
