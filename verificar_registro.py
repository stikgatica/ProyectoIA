"""Verificador del registro de ejecucion - CORE 41."""

import argparse
import re
import subprocess
import sys
from pathlib import Path

from escenarios import ESCENARIOS

from registrar_ejecucion import (
    INICIO,
    FIN,
    SECCIONES,
    estado_codigo
)


REGISTRO = Path("docs/registro_ejecucion.md")

MINIMO_CARACTERES = 40

COMMIT = re.compile(
    r"\| Commit del código \| ([0-9a-f]{7,40}) \(([^)]+)\) \|"
)

CIFRA = re.compile(
    r"Escenarios: (\d+) de (\d+) cumplidos"
)

FILA = re.compile(
    r"^\| (E-\d+) \| ([^|]+) \| ([^|]+) \|$",
    re.M
)

PRUEBAS = re.compile(
    r"Pruebas automáticas: (\d+) pasan, (\d+) fallan"
)

CLAVE_GOOGLE = re.compile(
    r"AIza[0-9A-Za-z_-]{35}"
)

ASIGNACION = re.compile(
    r"\b[A-Z][A-Z0-9_]*_(?:KEY|TOKEN|SECRET|PASSWORD)"
    r"\s*=\s*[^\s]+"
)


def git(*args):

    r = subprocess.run(
        ["git", *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace"
    )

    return r.returncode, r.stdout.strip()


def seccion(texto, titulo):

    patron = (
        rf"^## {re.escape(titulo)}\n"
        rf"(.*?)(?=^## |\Z)"
    )

    m = re.search(patron, texto, re.M | re.S)

    return m.group(1).strip() if m else None


def estructura(texto):

    if texto.count(INICIO) != 1 or texto.count(FIN) != 1:

        return False, "faltan o se duplican marcas AUTO"

    if texto.index(INICIO) >= texto.index(FIN):

        return False, "orden incorrecto de marcas AUTO"

    manual = texto.split(FIN, 1)[1]

    faltan = [
        s for s in SECCIONES
        if seccion(manual, s) is None
    ]

    if faltan:

        return False, f"faltan las secciones {faltan}"

    return True, "zona automática y tres secciones manuales"


def manual_completo(texto):

    manual = texto.split(FIN, 1)[-1]

    problemas = []

    for titulo in SECCIONES:

        cuerpo = seccion(manual, titulo) or ""

        if "[COMPLETAR]" in cuerpo:

            problemas.append(
                f"'{titulo}' sigue sin completar"
            )

        elif len(cuerpo) < MINIMO_CARACTERES:

            problemas.append(
                f"'{titulo}' es demasiado breve"
            )

    if problemas:

        return False, "; ".join(problemas)

    return True, "las tres secciones están escritas"


def commit_vigente(texto):

    m = COMMIT.search(texto)

    if not m:

        return False, "falta el commit del código"

    hash_, estado = m.groups()

    if estado != "sin cambios":

        return False, f"se ejecutó {estado}"

    codigo, _ = git(
        "cat-file", "-e", f"{hash_}^{{commit}}"
    )

    if codigo != 0:

        return False, "el commit registrado no existe"

    codigo, cambios = git(
        "diff", "--name-only", hash_, "HEAD"
    )

    if codigo != 0:

        return False, "no se pudo comparar el commit"

    de_codigo = [
        f for f in cambios.splitlines()
        if not f.startswith("docs/")
    ]

    if de_codigo:

        return False, (
            f"el código cambió después de "
            f"{hash_[:7]}: {de_codigo[:3]}"
        )

    pendientes = estado_codigo()

    if pendientes:

        return False, (
            f"cambios sin confirmar: {pendientes[:3]}"
        )

    return True, (
        f"{hash_[:7]} sigue siendo el código actual"
    )


def cifras_coherentes(texto):

    m = CIFRA.search(texto)
    p = PRUEBAS.search(texto)

    if not (m and p):

        return False, "faltan cifras de escenarios o pruebas"

    cumplidos, total = map(int, m.groups())

    pruebas_pasan, pruebas_fallan = map(int, p.groups())

    filas = FILA.findall(texto)

    pasan = sum(
        resultado.strip() == "pasa"
        for _, _, resultado in filas
    )

    ids = [identificador for identificador, _, _ in filas]

    esperados = [
        caso["id"] for caso in ESCENARIOS
    ]

    problemas = []

    if total != len(ESCENARIOS):

        problemas.append(
            f"declara {total} escenarios, "
            f"pero escenarios.py tiene {len(ESCENARIOS)}"
        )

    if sorted(ids) != sorted(esperados):

        problemas.append(
            "los identificadores de escenarios no coinciden"
        )

    if (len(filas), pasan) != (total, cumplidos):

        problemas.append(
            f"la tabla suma {pasan} de {len(filas)}, "
            f"la cifra dice {cumplidos} de {total}"
        )

    if cumplidos != total:

        problemas.append(
            "no se cumplieron todos los escenarios"
        )

    if pruebas_fallan != 0:

        problemas.append(
            f"hay {pruebas_fallan} pruebas fallidas"
        )

    if pruebas_pasan <= 0:

        problemas.append(
            "no hay pruebas aprobadas registradas"
        )

    if problemas:

        return False, "; ".join(problemas)

    return True, (
        f"{cumplidos} de {total}; "
        f"{pruebas_pasan} pruebas pasan"
    )


def respaldos_declarados(texto):

    componentes = re.findall(
        r"^\| ([^|]+) \| respaldo \|$",
        texto,
        re.M
    )

    if not componentes:

        return True, "no se usó ningún respaldo"

    limites = seccion(
        texto, "Qué no se probó"
    ) or ""

    problemas = []

    for componente in componentes:

        componente = componente.strip()

        if (
            componente.lower() not in limites.lower()
            or "respaldo" not in limites.lower()
        ):

            problemas.append(componente)

    if problemas:

        return False, (
            f"respaldos no declarados: {problemas}"
        )

    return True, "todos los respaldos están declarados"


def sin_secretos(texto):

    if (
        CLAVE_GOOGLE.search(texto)
        or ASIGNACION.search(texto)
    ):

        return False, "el registro tiene forma de secreto"

    codigo, versionados = git(
        "ls-files", "--",
        ".env", ".secrets/", "credenciales.json"
    )

    if codigo != 0:

        return False, "no se pudo revisar Git"

    if versionados:

        return False, "hay archivos sensibles versionados"

    ruta = Path(".secrets/sigra_demo_token.txt")

    if ruta.exists():

        valor = ruta.read_text(
            encoding="utf-8"
        ).strip()

        if valor and valor in texto:

            return False, "secreto de demostración detectado"

    return True, "ningún secreto detectado"


COMPROBACIONES = [
    ("REG-1", "estructura del registro", estructura),
    ("REG-2", "secciones manuales escritas", manual_completo),
    ("REG-3", "commit vigente", commit_vigente),
    ("REG-4", "cifras coherentes con la tabla", cifras_coherentes),
    ("REG-5", "respaldos declarados", respaldos_declarados),
    ("REG-6", "sin secretos", sin_secretos)
]


def ejecutar(ruta):

    if not ruta.is_file():

        print(f"FALLA REG-1: no existe {ruta}")

        return False

    texto = ruta.read_text(encoding="utf-8")

    cumplidas = 0

    print("VERIFICADOR DEL REGISTRO - SIGRA")
    print("-" * 60)

    for id_, descripcion, prueba in COMPROBACIONES:

        try:

            ok, evidencia = prueba(texto)

        except Exception as error:

            ok = False

            evidencia = type(error).__name__

        estado = "PASA" if ok else "FALLA"

        print(
            f"{estado:5} {id_} {descripcion}"
            f" -> {evidencia}"
        )

        cumplidas += int(ok)

    total = len(COMPROBACIONES)

    print("-" * 60)

    print(
        f"{cumplidas} de {total} "
        "comprobaciones cumplidas"
    )

    return cumplidas == total


if __name__ == "__main__":

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "archivo",
        nargs="?",
        type=Path,
        default=REGISTRO
    )

    args = parser.parse_args()

    sys.exit(
        0 if ejecutar(args.archivo) else 1
    )
