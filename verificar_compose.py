"""Verificacion estatica de Docker Compose - SIGRA."""

import argparse
import json
import subprocess
import sys
from pathlib import Path


def ejecutar(*args):
    return subprocess.run(
        list(args),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=30
    )


def version_fija(imagen):
    if not imagen:
        return False

    nombre = imagen.rsplit("/", 1)[-1]

    return (
        ":" in nombre
        and nombre.rsplit(":", 1)[1] not in ("", "latest")
    )


def secretos_servicio(servicio):
    return {
        s if isinstance(s, str) else s.get("source")
        for s in servicio.get("secrets", [])
    }


def tiene_salud(servicio):
    salud = servicio.get("healthcheck", {})
    prueba = salud.get("test", [])

    return bool(
        prueba
        and prueba[0] != "NONE"
        and not salud.get("disable", False)
    )


def verificar(archivo):

    print("VERIFICADOR ESTATICO COMPOSE - SIGRA")
    print(f"Archivo: {archivo}")
    print("-" * 60)

    ruta = Path(archivo).resolve()

    resultado = ejecutar(
        "docker", "compose",
        "-f", str(ruta),
        "config", "--format", "json"
    )

    if resultado.returncode != 0:
        print("FALLA: configuracion Compose invalida")
        return False

    config = json.loads(resultado.stdout)

    servicios = config.get("services", {})
    api = servicios.get("api", {})
    interfaz = servicios.get("interfaz", {})

    reglas = []

    reglas.append((
        "C-1",
        "servicios api e interfaz",
        {"api", "interfaz"}.issubset(servicios)
    ))

    reglas.append((
        "C-2",
        "imagenes con versiones fijas",
        version_fija(api.get("image"))
        and version_fija(interfaz.get("image"))
    ))

    dependencia = interfaz.get(
        "depends_on", {}
    ).get("api", {})

    reglas.append((
        "C-3",
        "healthchecks y dependencia saludable",
        tiene_salud(api)
        and tiene_salud(interfaz)
        and dependencia.get("condition") == "service_healthy"
    ))

    redes_api = set(api.get("networks", {}))
    redes_interfaz = set(interfaz.get("networks", {}))

    reglas.append((
        "C-4",
        "red compartida y nombre de servicio",
        bool(redes_api & redes_interfaz)
        and interfaz.get("environment", {}).get(
            "API_URL"
        ) == "http://api:8000"
    ))

    nombre = "sigra_demo_token"

    secreto = config.get("secrets", {}).get(nombre, {})

    reglas.append((
        "C-5",
        "secreto exclusivo de la API",
        bool(secreto.get("file"))
        and nombre in secretos_servicio(api)
        and nombre not in secretos_servicio(interfaz)
    ))

    puertos = (
        api.get("ports", [])
        + interfaz.get("ports", [])
    )

    ignorado = ejecutar(
        "git", "check-ignore",
        ".secrets/sigra_demo_token.txt"
    )

    rastreado = ejecutar(
        "git", "ls-files", "--", ".secrets/"
    )

    reglas.append((
        "C-6",
        "puertos locales y secreto fuera de Git",
        bool(api.get("ports"))
        and bool(interfaz.get("ports"))
        and all(
            p.get("host_ip") == "127.0.0.1"
            for p in puertos
        )
        and ignorado.returncode == 0
        and rastreado.returncode == 0
        and not rastreado.stdout.strip()
    ))

    aprobadas = 0

    for identificador, descripcion, ok in reglas:

        estado = "PASA" if ok else "FALLA"

        print(f"{estado:5} {identificador} {descripcion}")

        aprobadas += int(bool(ok))

    print("-" * 60)
    print(f"{aprobadas} de {len(reglas)} reglas cumplidas")

    return aprobadas == len(reglas)


if __name__ == "__main__":

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "archivo",
        nargs="?",
        default="compose.yaml"
    )

    args = parser.parse_args()

    try:
        sys.exit(0 if verificar(args.archivo) else 1)

    except (
        OSError,
        ValueError,
        subprocess.TimeoutExpired
    ) as error:

        print(f"ERROR: {type(error).__name__}")
        sys.exit(1)
