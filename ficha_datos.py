"""Extrae los datos estructurados de la ficha SIGRA."""

import re
from pathlib import Path

RUTA = "docs/ficha_diseno_funcional.md"


def cargar(ruta=RUTA):
    texto = Path(ruta).read_text(encoding="utf-8")

    secciones = {}

    patron = r"(?ms)^## (\d+)\. [^\n]+\n(.*?)(?=^## \d+\. |\Z)"

    for numero, contenido in re.findall(patron, texto):
        secciones[int(numero)] = contenido.strip()

    texto2 = secciones.get(2, "")
    texto4 = secciones.get(4, "")
    texto5 = secciones.get(5, "")

    rf = dict(re.findall(
        r"(?m)^- (RF-\d{2}): (.+)$", texto2
    ))

    rnf = dict(re.findall(
        r"(?m)^- (RNF-\d{2}): (.+)$", texto2
    ))

    cajones = {}

    for categoria in [
        "Imprescindible", "Deseable", "Fuera de alcance"
    ]:
        coincidencia = re.search(
            rf"(?m)^- {categoria}: (.+)$", texto2
        )

        cajones[categoria] = re.findall(
            r"RF-\d{2}",
            coincidencia.group(1) if coincidencia else ""
        )

    criterios = []

    for codigo, referencias, descripcion in re.findall(
        r"(?m)^- (CA-\d{2}) \(([^)]+)\): (.+)$",
        texto4
    ):
        criterios.append({
            "id": codigo,
            "cubre": re.findall(r"RN?F-\d{2}", referencias),
            "texto": descripcion
        })

    hitos = []

    patron_hito = (
        r"(?m)^- (H\d+) \((\d+(?:\.\d+)?) h\): "
        r"(.+?)\. Cubre: (.+?)\. Se comprueba con: (.+)$"
    )

    for codigo, horas, descripcion, cubre, pruebas in re.findall(
        patron_hito, texto5
    ):
        hitos.append({
            "id": codigo,
            "horas": float(horas),
            "texto": descripcion,
            "cubre": re.findall(r"RN?F-\d{2}", cubre),
            "criterios": re.findall(r"CA-\d{2}", pruebas)
        })

    def extraer_horas(etiqueta):
        resultado = re.search(
            rf"(?m)^{etiqueta}: (\d+(?:\.\d+)?) h$",
            texto5
        )
        return float(resultado.group(1)) if resultado else None

    return {
        "rf": rf,
        "rnf": rnf,
        "cajones": cajones,
        "criterios": criterios,
        "hitos": hitos,
        "disponibles": extraer_horas("Horas disponibles"),
        "margen": extraer_horas("Margen de imprevistos"),
        **{
            f"texto{n}": secciones.get(n, "")
            for n in range(1, 6)
        }
    }
