"""Resumen de coherencia de la ficha funcional de SIGRA."""

from ficha_datos import cargar


def mostrar(elementos):
    return ", ".join(sorted(elementos)) if elementos else "ninguno"


def main():
    ficha = cargar()

    rf = ficha["rf"]
    rnf = ficha["rnf"]
    cajones = ficha["cajones"]
    criterios = ficha["criterios"]
    hitos = ficha["hitos"]

    exigidos = set(cajones["Imprescindible"]) | set(rnf)

    cubiertos = {
        requisito
        for criterio in criterios
        for requisito in criterio["cubre"]
    }

    sin_criterio = exigidos - cubiertos

    ids_criterios = {
        criterio["id"]
        for criterio in criterios
    }

    criterios_probados = {
        criterio
        for hito in hitos
        for criterio in hito["criterios"]
    }

    criterios_sueltos = ids_criterios - criterios_probados

    hitos_sueltos = {
        hito["id"]
        for hito in hitos
        if not hito["criterios"]
    }

    horas_planificadas = sum(h["horas"] for h in hitos)

    disponibles = ficha["disponibles"]
    margen = ficha["margen"]

    print(f"RF: {len(rf)} | RNF: {len(rnf)}")

    print(
        f"Alcance: imprescindibles {len(cajones['Imprescindible'])}, "
        f"deseables {len(cajones['Deseable'])}, "
        f"fuera de alcance {len(cajones['Fuera de alcance'])}"
    )

    print(f"Criterios de aceptacion: {len(criterios)}")

    print(
        "Imprescindibles y RNF sin criterio:",
        mostrar(sin_criterio)
    )

    if disponibles is None or margen is None:
        print("ERROR: faltan horas disponibles o margen")
        raise SystemExit(1)

    tope = disponibles - margen

    print(
        f"Hitos: {len(hitos)} | "
        f"Horas planificadas: {horas_planificadas:.1f} h "
        f"de {tope:.1f} h posibles "
        f"({disponibles:.1f} h menos {margen:.1f} h de margen)"
    )

    print(
        "Criterios que ningun hito comprueba:",
        mostrar(criterios_sueltos)
    )

    print(
        "Hitos sin criterio:",
        mostrar(hitos_sueltos)
    )

    if (
        sin_criterio
        or criterios_sueltos
        or hitos_sueltos
        or horas_planificadas > tope
    ):
        raise SystemExit("ERROR: la ficha presenta inconsistencias")


if __name__ == "__main__":
    main()
