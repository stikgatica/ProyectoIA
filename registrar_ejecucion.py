"""Generador del registro de ejecucion completa - CORE 41."""

import json
import re
import subprocess
import sys

from datetime import datetime, timezone
from pathlib import Path

from escenarios import ESCENARIOS, ejecutar_escenarios


REGISTRO = Path("docs/registro_ejecucion.md")
DATOS = Path("docs/registro_ejecucion_datos.json")

INICIO = "<!-- AUTO:INICIO -->"
FIN = "<!-- AUTO:FIN -->"

SECCIONES = [
    "Qué se observó",
    "Qué no se probó",
    "Siguiente paso"
]

# Archivos pendientes de actividades anteriores
# que no forman parte de la ejecucion de SIGRA.
PENDIENTES_CORE34 = {
    "ficha_datos.py",
    "presupuesto_alcance.py",
    "resumen_ficha.py",
    "verificar_ficha.py",
    "verificar_ficha_completa.py",
    "sigra_m3/evidencias/bloque33_verificacion.txt",
    "sigra_m3/evidencias/bloque34_presupuesto.txt",
    "sigra_m3/evidencias/bloque34_resumen.txt",
    "sigra_m3/evidencias/bloque34_verificacion_preliminar.txt"
}


def comando(*args):

    return subprocess.check_output(
        list(args),
        text=True,
        encoding="utf-8",
        errors="replace"
    ).rstrip()


def estado_codigo():

    salida = comando(
        "git", "status", "--porcelain=v1",
        "--untracked-files=all", "--no-renames"
    )

    cambios = []

    for linea in salida.splitlines():

        estado = linea[:2]
        archivo = linea[3:]

        if archivo.startswith("docs/"):
            continue

        if (
            estado == "??"
            and archivo in PENDIENTES_CORE34
        ):
            continue

        cambios.append(archivo)

    return cambios


def ejecutar_pruebas():

    r = subprocess.run(
        [
            sys.executable,
            "-m", "pytest", "-q",
            "tests", "sigra_m3/test_sigra.py",
            "--color=no"
        ],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace"
    )

    if r.returncode != 0:
        raise RuntimeError(
            "La suite de pruebas no termino correctamente"
        )

    coincidencias = re.findall(
        r"(\d+) passed", r.stdout
    )

    if not coincidencias:
        raise RuntimeError(
            "No se pudo obtener el total de pruebas"
        )

    return {
        "pasan": int(coincidencias[-1]),
        "fallan": 0,
        "codigo_salida": r.returncode
    }


def conservar_manual():

    if REGISTRO.exists():

        texto = REGISTRO.read_text(
            encoding="utf-8"
        )

        if FIN not in texto:
            raise RuntimeError(
                "Registro existente sin marca AUTO:FIN"
            )

        return texto.split(FIN, 1)[1]

    return "\n\n" + "\n\n".join(
        f"## {titulo}\n\n[COMPLETAR]"
        for titulo in SECCIONES
    ) + "\n"


def main():

    cambios = estado_codigo()

    if cambios:

        print("FALLA: codigo sin confirmar:")

        for archivo in cambios:
            print("-", archivo)

        return 1

    commit = comando("git", "rev-parse", "HEAD")

    manual = conservar_manual()

    fecha = datetime.now(timezone.utc).isoformat()

    resultados = ejecutar_escenarios()

    total = len(ESCENARIOS)

    cumplidos = sum(
        r["cumple"] for r in resultados
    )

    if cumplidos != total:
        print("FALLA: escenarios incompletos")
        return 1

    pruebas = ejecutar_pruebas()

    docker = comando("docker", "--version")

    compose = comando(
        "docker", "compose", "version"
    )

    if estado_codigo():
        print("FALLA: el codigo cambio durante la corrida")
        return 1

    if comando("git", "rev-parse", "HEAD") != commit:
        print("FALLA: el commit cambio durante la corrida")
        return 1

    datos = {
        "proyecto": "SIGRA",
        "fecha_utc": fecha,
        "commit": commit,
        "estado_codigo": "sin cambios",
        "modo_modelo": "simulado",
        "formato": "directo",
        "docker": docker,
        "compose": compose,
        "escenarios": resultados,
        "pruebas": pruebas
    }

    DATOS.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    DATOS.write_text(
        json.dumps(
            datos,
            ensure_ascii=False,
            indent=2,
            allow_nan=False
        ) + "\n",
        encoding="utf-8"
    )

    lineas = [
        "# Registro de ejecución completa - SIGRA",
        "",
        INICIO,
        "",
        "| Dato | Valor |",
        "|---|---|",
        f"| Fecha UTC | {fecha} |",
        f"| Commit del código | {commit} (sin cambios) |",
        f"| Docker | {docker} |",
        f"| Docker Compose | {compose} |",
        "| Formato | directo |",
        "",
        "### Componentes",
        "",
        "| Componente | Modo |",
        "|---|---|",
        "| Interfaz | real |",
        "| API FastAPI | real |",
        "| Transporte HTTP | real |",
        "| Recuperación | simulado |",
        "| Modelo | simulado |",
        "",
        "### Resultados",
        "",
        f"Escenarios: {cumplidos} de {total} cumplidos",
        "",
        "| ID | Escenario | Resultado |",
        "|---|---|---|"
    ]

    for r in resultados:

        estado = "pasa" if r["cumple"] else "falla"

        lineas.append(
            f"| {r['id']} | "
            f"{r['descripcion']} | {estado} |"
        )

    lineas.extend([
        "",
        f"Pruebas automáticas: {pruebas['pasan']} "
        f"pasan, {pruebas['fallan']} fallan",
        "",
        "### Trazabilidad y tiempos",
        "",
        "| Caso | HTTP | Motor ms | HTTP ms | Traza | Fuentes |",
        "|---|---|---|---|---|---|"
    ])

    for r in resultados:

        s = r["salida"]

        fuentes = ", ".join(s["fuentes"]) or "Ninguna"

        lineas.append(
            f"| {r['id']} | {r['estado_http']} | "
            f"{s['latencia_ms']} | "
            f"{r['latencia_http_ms']} | "
            f"{s['trace_id']} | {fuentes} |"
        )

    lineas.extend([
        "",
        "Datos completos: [Registro JSON](registro_ejecucion_datos.json).",
        "",
        "Motor simulado deliberadamente; sin respaldo automático.",
        "",
        "Los archivos pendientes del CORE 34 no intervienen "
        "en la ejecución.",
        "",
        FIN
    ])

    REGISTRO.write_text(
        "\n".join(lineas) + manual,
        encoding="utf-8"
    )

    print("OK: registro automatico generado")
    print("Commit:", commit)
    print(f"Escenarios: {cumplidos}/{total}")
    print("Pruebas aprobadas:", pruebas["pasan"])
    print("Documento:", REGISTRO)
    print("Datos:", DATOS)
    print("Secciones manuales conservadas")

    return 0


if __name__ == "__main__":

    sys.exit(main())
