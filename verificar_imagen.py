"""Verificacion dinamica de la imagen SIGRA - Bloque 37."""

import argparse
import subprocess
import sys
import time
import uuid

import httpx2

from casos import CASOS, ejecutar_caso


IMAGEN = "sigra-m3-api:0.1.0"
PUERTO = 8099

REGLAS = {
    "IMG-1": "la imagen existe",
    "IMG-2": "responde /salud",
    "IMG-3": "no corre como root",
    "IMG-4": "sin archivos sensibles",
    "IMG-5": "la tabla de casos pasa",
    "IMG-6": "el contenedor esta sano",
}


def docker(*args):
    return subprocess.run(
        ["docker", *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=60
    )


def informar(resultados, regla, ok, evidencia):
    resultados[regla] = bool(ok)

    estado = "PASA" if ok else "FALLA"

    print(
        f"{estado:5} {regla} "
        f"{REGLAS[regla]} -> {evidencia}",
        flush=True
    )


def esperar_salud(cliente, segundos=30):
    limite = time.monotonic() + segundos

    while time.monotonic() < limite:
        try:
            r = cliente.get("/salud")

            if r.status_code == 200:
                datos = r.json()

                if (
                    datos.get("estado") == "ok"
                    and datos.get("modo") == "simulado"
                ):
                    return True

        except (httpx2.RequestError, ValueError):
            pass

        time.sleep(1)

    return False


def esperar_healthy(nombre, segundos=30):
    limite = time.monotonic() + segundos
    estado = "desconocido"

    while time.monotonic() < limite:

        r = docker(
            "inspect",
            "--format",
            "{{.State.Health.Status}}",
            nombre
        )

        if r.returncode != 0:
            return False, "no se pudo inspeccionar"

        estado = r.stdout.strip()

        if estado == "healthy":
            return True, estado

        time.sleep(1)

    return False, estado


def verificar(imagen, puerto):
    resultados = {}
    nombre = "sigra-verificacion-" + uuid.uuid4().hex[:8]
    url = f"http://127.0.0.1:{puerto}"
    limpieza_ok = True
    arranque_intentado = False

    print("VERIFICADOR DE IMAGEN SIGRA")
    print(f"Imagen: {imagen}")
    print(f"Contenedor: {nombre}")
    print(f"Servidor: {url}")
    print("-" * 60)

    try:
        r = docker("image", "inspect", imagen)

        informar(
            resultados, "IMG-1",
            r.returncode == 0, imagen
        )

        if r.returncode != 0:
            raise RuntimeError("La imagen no existe")

        arranque_intentado = True

        r = docker(
            "run", "-d", "--rm",
            "--name", nombre,
            "-p", f"127.0.0.1:{puerto}:8000",
            imagen
        )

        if r.returncode != 0:
            raise RuntimeError(r.stderr.strip())

        with httpx2.Client(
            base_url=url,
            timeout=5
        ) as cliente:

            disponible = esperar_salud(cliente)

            informar(
                resultados, "IMG-2",
                disponible,
                "/salud en modo simulado"
            )

            r = docker("exec", nombre, "id", "-u")

            uid = r.stdout.strip()

            informar(
                resultados, "IMG-3",
                r.returncode == 0
                and uid.isdigit()
                and int(uid) != 0,
                f"UID={uid}"
            )

            codigo = (
                "from pathlib import Path; "
                "nombres={'.env','.git','.venv',"
                "'credenciales.json'}; "
                "encontrados=[str(p) for p in "
                "Path('.').rglob('*') if "
                "p.name in nombres or "
                "p.name.startswith('.env.')]; "
                "print(encontrados); "
                "raise SystemExit(bool(encontrados))"
            )

            r = docker(
                "exec", nombre,
                "python", "-c", codigo
            )

            informar(
                resultados, "IMG-4",
                r.returncode == 0,
                f"Archivos encontrados: {r.stdout.strip()}"
            )

            aprobados = 0

            if disponible:
                for caso in CASOS:
                    ok, estado, _ = ejecutar_caso(
                        cliente, caso
                    )

                    if ok:
                        aprobados += 1
                    else:
                        print(
                            f"  FALLA {caso['id']}: "
                            f"esperado={caso['estado']} "
                            f"real={estado}"
                        )

            informar(
                resultados, "IMG-5",
                disponible and aprobados == len(CASOS),
                f"{aprobados} de {len(CASOS)} casos"
            )

        ok, estado = esperar_healthy(nombre)

        informar(
            resultados, "IMG-6",
            ok, estado
        )

    except (
        RuntimeError,
        OSError,
        subprocess.TimeoutExpired,
        httpx2.RequestError
    ) as exc:

        print(f"ERROR: {exc}")

    finally:

        if arranque_intentado:
            try:
                docker("rm", "-f", nombre)

                revision = docker(
                    "container", "ls", "-a",
                    "--filter", f"name=^{nombre}$",
                    "--format", "{{.Names}}"
                )

                limpieza_ok = (
                    revision.returncode == 0
                    and not revision.stdout.strip()
                )

            except (OSError, subprocess.TimeoutExpired):
                limpieza_ok = False

            print(
                "OK: contenedor temporal eliminado"
                if limpieza_ok
                else "ERROR: no se pudo confirmar la limpieza"
            )

    for regla in REGLAS:
        if regla not in resultados:
            informar(
                resultados, regla, False,
                "comprobacion no completada"
            )

    cumplidas = sum(resultados.values())

    print("-" * 60)
    print(f"{cumplidas} de {len(REGLAS)} comprobaciones cumplidas")

    return cumplidas == len(REGLAS) and limpieza_ok


if __name__ == "__main__":

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "imagen",
        nargs="?",
        default=IMAGEN
    )

    parser.add_argument(
        "--puerto",
        type=int,
        default=PUERTO
    )

    args = parser.parse_args()

    sys.exit(
        0 if verificar(args.imagen, args.puerto) else 1
    )
