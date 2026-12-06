"""Verificador de entrega completa - CORE 38 SIGRA."""

import json
import re
import subprocess
import sys

from pathlib import Path


SECCIONES = (
    "Requisitos",
    "Configuración",
    "Cómo arrancar",
    "Cómo comprobar que funciona",
    "Cómo detener",
    "Problemas frecuentes"
)

CRITERIOS = [
    f"VC-{n}" for n in range(1, 7)
]

ESTADOS = ("PASA", "FALLA")

DECISIONES = (
    "aceptado",
    "rechazado",
    "aplazado"
)

RUTA_REVISION = Path(
    "docs/verificacion_cruzada.md"
)


def leer(ruta):

    ruta = Path(ruta)

    return (
        ruta.read_text(encoding="utf-8")
        if ruta.is_file()
        else None
    )


def ejecutar(*args):

    return subprocess.run(
        list(args),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=300
    )


def configuracion():

    r = ejecutar(
        "docker", "compose",
        "config", "--format", "json"
    )

    if r.returncode != 0:
        return None

    return json.loads(r.stdout)


def seccion(texto, titulo):

    patron = (
        rf"^## {re.escape(titulo)}\n"
        rf"(.*?)(?=^## |\Z)"
    )

    m = re.search(
        patron, texto, re.M | re.S
    )

    return m.group(1).strip() if m else ""


def composicion_valida():

    datos = configuracion()

    if datos is None:

        return False, "Compose invalido"

    servicios = datos.get("services", {})

    if len(servicios) < 2:

        return False, "se requieren al menos dos servicios"

    for nombre, servicio in servicios.items():

        imagen = servicio.get("image", "")

        etiqueta = imagen.rsplit("/", 1)[-1]

        if (
            ":" not in etiqueta
            or etiqueta.endswith(":latest")
            or etiqueta.endswith(":")
        ):

            return False, f"imagen sin version fija: {nombre}"

    if not any(
        s.get("depends_on")
        for s in servicios.values()
    ):

        return False, "falta depends_on"

    return True, (
        f"servicios {sorted(servicios)} con depends_on"
    )


def readme_con_secciones():

    texto = leer("README.md")

    if texto is None:

        return False, "no existe README.md"

    titulos = re.findall(
        r"^## (.+)$", texto, re.M
    )

    faltan = [
        s for s in SECCIONES
        if s not in titulos
    ]

    if faltan:

        return False, f"faltan secciones: {faltan}"

    return True, "las seis secciones estan"


def variables_documentadas():

    ejemplo = leer(".env.example")

    readme = leer("README.md")

    if ejemplo is None or readme is None:

        return False, "falta .env.example o README.md"

    nombres = re.findall(
        r"^([A-Z][A-Z0-9_]*)=",
        ejemplo,
        re.M
    )

    contenido = seccion(
        readme, "Configuración"
    )

    faltan = [
        n for n in nombres
        if n not in contenido
    ]

    if faltan:

        return False, f"variables sin documentar: {faltan}"

    return True, f"variables explicadas: {nombres}"


def archivos_existentes():

    readme = leer("README.md")

    if readme is None:

        return False, "no existe README.md"

    texto = re.sub(
        r"https?://[^\s`]+",
        "",
        readme
    )

    # promedio.md es una referencia logica
    # del corpus simulado, no un archivo fisico.
    texto = texto.replace(
        "fuente promedio.md",
        "fuente simulada"
    )

    patron = (
        r"(?<![\w./-])"
        r"(?:[\w.-]+/)*"
        r"[\w.-]+\."
        r"(?:py|md|txt|yaml|yml|json|png)"
        r"(?![\w./-])"
    )

    archivos = set(
        re.findall(patron, texto)
    )

    archivos.update(
        re.findall(
            r"(?<![\w./-])(?:interfaz/)?Dockerfile\b",
            texto
        )
    )

    archivos.update({
        ".env.example",
        ".gitignore",
        ".dockerignore"
    })

    faltan = sorted(
        a for a in archivos
        if not Path(a).is_file()
    )

    if faltan:

        return False, f"archivos inexistentes: {faltan}"

    return True, (
        f"existen los {len(archivos)} archivos comprobados"
    )


def puertos_documentados():

    datos = configuracion()

    readme = leer("README.md")

    if datos is None or readme is None:

        return False, "falta Compose o README"

    puertos = {
        str(p["published"])
        for s in datos["services"].values()
        for p in s.get("ports", [])
        if p.get("published")
    }

    contenido = seccion(
        readme, "Cómo arrancar"
    )

    faltan = sorted(
        p for p in puertos
        if not re.search(
            rf"https?://[^\s/:]+:{re.escape(p)}\b",
            contenido
        )
    )

    if not puertos or faltan:

        return False, f"puertos sin documentar: {faltan}"

    return True, (
        f"puertos documentados: {sorted(puertos)}"
    )


def revision_valida():

    texto = leer(RUTA_REVISION)

    if texto is None:

        return False, f"no existe {RUTA_REVISION}"

    errores = []

    for campo in (
        "Revisor",
        "Repositorio revisado",
        "Fecha"
    ):

        m = re.search(
            rf"^{campo}: (.+)$",
            texto,
            re.M
        )

        if (
            not m
            or "pendiente" in m.group(1).lower()
            or "[COMPLETAR]" in m.group(1)
        ):

            errores.append(
                f"campo incompleto: {campo}"
            )

    if not re.search(
        r"^Se siguió únicamente: README\.md$",
        texto,
        re.M
    ):

        errores.append(
            "falta confirmar uso exclusivo del README"
        )

    estados = {}

    for criterio in CRITERIOS:

        m = re.findall(
            rf"^- {criterio} \([^)]+\): (\w+) - (.+)$",
            texto,
            re.M
        )

        if len(m) != 1 or m[0][0] not in ESTADOS:

            errores.append(
                f"{criterio} sin resultado PASA o FALLA"
            )

        else:

            estados[criterio] = m[0][0]

    hallazgos = re.findall(
        r"^- Hallazgo \d+ \((VC-[1-6])\): .+\n"
        r"  Decisión: (\w+) - .+$",
        texto,
        re.M
    )

    for criterio, decision in hallazgos:

        if decision not in DECISIONES:

            errores.append(
                f"decision invalida: {decision}"
            )

    citados = {
        criterio
        for criterio, decision in hallazgos
    }

    for criterio, estado in estados.items():

        if estado == "FALLA" and criterio not in citados:

            errores.append(
                f"{criterio} falla y no tiene hallazgo"
            )

    cantidad_hallazgos = len(
        re.findall(
            r"^- Hallazgo \d+ ",
            texto,
            re.M
        )
    )

    if cantidad_hallazgos != len(hallazgos):

        errores.append(
            "hay hallazgos sin decision correctamente escrita"
        )

    if (
        not hallazgos
        and not re.search(
            r"^Sin hallazgos\.?$", texto, re.M
        )
    ):

        errores.append(
            "faltan hallazgos o declaracion Sin hallazgos"
        )

    if errores:

        return False, "; ".join(errores)

    return True, (
        f"{len(estados)} criterios y "
        f"{len(hallazgos)} hallazgos"
    )


def sin_secretos():

    r = ejecutar(
        sys.executable,
        "buscar_secretos.py"
    )

    lineas = r.stdout.strip().splitlines()

    ultima = (
        lineas[-1]
        if lineas
        else "verificador de secretos sin resultado"
    )

    return r.returncode == 0, ultima


COMPROBACIONES = [
    ("ENT-1", "composicion con dos servicios",
     composicion_valida),

    ("ENT-2", "README con las secciones",
     readme_con_secciones),

    ("ENT-3", "variables explicadas",
     variables_documentadas),

    ("ENT-4", "archivos citados existen",
     archivos_existentes),

    ("ENT-5", "puertos documentados",
     puertos_documentados),

    ("ENT-6", "verificacion cruzada registrada",
     revision_valida),

    ("ENT-7", "sin secretos",
     sin_secretos)
]


def main():

    aprobadas = 0

    print("VERIFICADOR DE ENTREGA - CORE 38")
    print("-" * 60)

    for id_, descripcion, prueba in COMPROBACIONES:

        try:

            ok, evidencia = prueba()

        except Exception as error:

            ok = False
            evidencia = type(error).__name__

        estado = "PASA" if ok else "FALLA"

        print(
            f"{estado:5} {id_} {descripcion}"
            f" -> {evidencia}"
        )

        aprobadas += int(ok)

    print("-" * 60)

    print(
        f"{aprobadas} de 7 comprobaciones cumplidas"
    )

    return aprobadas == 7


if __name__ == "__main__":

    sys.exit(0 if main() else 1)
