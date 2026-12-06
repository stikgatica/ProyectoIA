"""Verificador propio de los bloques 33 y 34 de SIGRA."""

import json
from pathlib import Path

ruta = Path(__file__).with_name("ficha.json")
ficha = json.loads(ruta.read_text(encoding="utf-8"))


def verificar(condicion, mensaje):
    if not condicion:
        raise SystemExit(f"[ERROR] {mensaje}")
    print(f"[OK] {mensaje}")


campos = [
    "proyecto", "problema", "usuarios",
    "alcance", "exclusiones", "arquitectura",
    "requisitos", "hitos"
]

verificar(
    all(ficha.get(campo) for campo in campos),
    "Estructura de la ficha"
)

requisitos = ficha["requisitos"]
ids = [r["id"] for r in requisitos]

esperados = {
    "RF01", "RF02", "RF03",
    "RNF01", "RNF02", "RNF03", "RNF04"
}

verificar(
    set(ids) == esperados and len(ids) == len(esperados),
    "7 requisitos funcionales y no funcionales"
)

for r in requisitos:
    verificar(
        bool(r.get("descripcion")
             and r.get("criterio")
             and r.get("pruebas")),
        f"{r['id']}: criterio y pruebas definidos"
    )

negativos = {
    p for r in requisitos
    for p in r["pruebas"]
    if p.startswith("I") and p[1:].isdigit()
}

verificar(
    len(negativos) >= 1,
    f"{len(negativos)} casos negativos planificados"
)

hitos = ficha["hitos"]
ids_hitos = [h["id"] for h in hitos]

verificar(
    ids_hitos == ["H1", "H2", "H3", "H4", "H5"],
    "5 hitos de implementacion"
)

anteriores = set()

for h in hitos:
    verificar(
        set(h["depende"]) <= anteriores
        and bool(h["evidencia"]),
        f"{h['id']}: dependencias y evidencia"
    )
    anteriores.add(h["id"])

hallazgos = ficha["hallazgos_revision_tecnica"]

verificar(
    len(hallazgos) >= 2
    and all(h.get("hallazgo") and h.get("decision")
            for h in hallazgos),
    "Revision tecnica: hallazgos y decisiones"
)

revision = ficha["revision_cruzada"]

print("\nRESULTADO:")
print("Verificacion estructural: APROBADA")

if (
    revision.get("estado") == "completada"
    and revision.get("revisor")
    and len(revision.get("hallazgos", [])) >= 2
    and all(
        h.get("hallazgo") and h.get("decision")
        for h in revision["hallazgos"]
    )
):
    print("Revision cruzada humana: COMPLETADA")
else:
    print("Revision cruzada humana: PENDIENTE")
    print("CORE 34: pendiente de cierre completo")
