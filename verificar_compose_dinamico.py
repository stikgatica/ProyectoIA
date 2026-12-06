"""Verificacion dinamica de Docker Compose - SIGRA."""

import subprocess
import sys
import hashlib
from pathlib import Path

import httpx2

from casos import CASOS, ejecutar_caso


API = "http://127.0.0.1:8099"
INTERFAZ = "http://127.0.0.1:8081"

SERVICIOS = ("api", "interfaz")

IMAGENES = (
    "sigra-m3-api:0.1.0",
    "sigra-m3-interfaz:0.1.0"
)

SECRETO = "/run/secrets/sigra_demo_token"


def docker(*args):
    return subprocess.run(
        ["docker", *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=60
    )


def dentro(servicio, codigo):
    return docker(
        "compose", "exec", "-T",
        servicio, "python", "-c", codigo
    )


def comprobar_salud():

    for servicio in SERVICIOS:

        r = docker("compose", "ps", "-q", servicio)

        identificador = r.stdout.strip()

        if r.returncode != 0 or not identificador:
            return False

        r = docker(
            "inspect",
            "--format",
            "{{.State.Status}}|{{.State.Health.Status}}",
            identificador
        )

        if (
            r.returncode != 0
            or r.stdout.strip() != "running|healthy"
        ):
            return False

    return True


def comprobar_red():

    codigo = (
        "import json, urllib.request as u; "
        "r=u.urlopen('http://api:8000/salud', timeout=5); "
        "d=json.load(r); "
        "assert r.status==200; "
        "assert d['estado']=='ok'; "
        "assert d['modo']=='simulado'"
    )

    return dentro("interfaz", codigo).returncode == 0


def comprobar_e2e():

    with httpx2.Client(timeout=10) as cliente:

        pagina = cliente.get(INTERFAZ + "/")

        if pagina.status_code != 200:
            return False

        r = cliente.post(
            INTERFAZ + "/consultar",
            json={
                "pregunta": "Como calculo el promedio?",
                "curso": 5,
                "k": 3
            }
        )

        if r.status_code != 200:
            return False

        datos = r.json()

        return (
            bool(datos.get("respuesta"))
            and "promedio.md" in datos.get("fuentes", [])
            and bool(datos.get("trace_id"))
            and datos.get("modo") == "simulado"
            and datos.get("formato") == "directo"
            and isinstance(
                datos.get("latencia_ms"), (int, float)
            )
            and datos["latencia_ms"] >= 0
        )


def comprobar_http():

    aprobados = 0

    with httpx2.Client(
        base_url=API,
        timeout=10
    ) as cliente:

        for caso in CASOS:

            ok, estado, _ = ejecutar_caso(
                cliente, caso
            )

            aprobados += int(ok)

    print(
        f"  Matriz HTTP API: "
        f"{aprobados}/{len(CASOS)}"
    )

    with httpx2.Client(timeout=10) as cliente:

        r = cliente.post(
            INTERFAZ + "/consultar",
            json={
                "pregunta": "Como calculo el promedio?",
                "curso": 9,
                "k": 3
            }
        )

        print(
            "  Curso invalido desde interfaz:",
            r.status_code
        )

        return (
            aprobados == len(CASOS)
            and r.status_code == 422
        )


def comprobar_seguridad():

    for servicio in SERVICIOS:

        r = dentro(
            servicio,
            "import os; assert os.getuid()!=0"
        )

        if r.returncode != 0:
            return False

    codigo_api = (
        "from pathlib import Path; "
        "import os, hashlib; "
        f"valor=Path('{SECRETO}').read_text().strip(); "
        "assert len(valor)==64; "
        "assert valor not in os.environ.values(); "
        "print(hashlib.sha256(valor.encode()).hexdigest())"
    )

    r = dentro("api", codigo_api)

    local = Path(
        ".secrets/sigra_demo_token.txt"
    ).read_text(encoding="utf-8").strip()

    huella = hashlib.sha256(
        local.encode()
    ).hexdigest()

    if (
        r.returncode != 0
        or r.stdout.strip() != huella
    ):
        return False

    codigo_interfaz = (
        "from pathlib import Path; "
        f"assert not Path('{SECRETO}').exists()"
    )

    return (
        dentro(
            "interfaz", codigo_interfaz
        ).returncode == 0
    )


def comprobar_imagenes():

    codigo = (
        "from pathlib import Path; "
        "nombres={'.env','.git','.venv',"
        "'credenciales.json','.secrets',"
        "'sigra_demo_token.txt'}; "
        "archivos=[p for p in Path('/app').rglob('*') "
        "if p.name in nombres "
        "or p.name.startswith('.env.')]; "
        "assert not archivos; "
        f"assert not Path('{SECRETO}').exists()"
    )

    for imagen in IMAGENES:

        r = docker(
            "run", "--rm", "--network", "none",
            "--entrypoint", "python",
            imagen, "-c", codigo
        )

        if r.returncode != 0:
            return False

        print(f"  Imagen inspeccionada: {imagen}")

    return True


def verificar():

    reglas = [
        ("D-1", "servicios saludables",
         comprobar_salud),

        ("D-2", "comunicacion por red interna",
         comprobar_red),

        ("D-3", "consulta integrada E2E",
         comprobar_e2e),

        ("D-4", "contratos HTTP",
         comprobar_http),

        ("D-5", "usuarios y aislamiento del secreto",
         comprobar_seguridad),

        ("D-6", "imagenes sin archivos sensibles detectados",
         comprobar_imagenes),
    ]

    aprobadas = 0

    print("VERIFICADOR DINAMICO COMPOSE - SIGRA")
    print("-" * 60)

    for identificador, descripcion, prueba in reglas:

        try:
            ok = bool(prueba())

        except Exception as error:

            print(f"  Error: {type(error).__name__}")

            ok = False

        estado = "PASA" if ok else "FALLA"

        print(
            f"{estado:5} {identificador} {descripcion}"
        )

        aprobadas += int(ok)

    print("-" * 60)
    print(f"{aprobadas} de {len(reglas)} reglas cumplidas")

    return aprobadas == len(reglas)


if __name__ == "__main__":

    sys.exit(0 if verificar() else 1)
