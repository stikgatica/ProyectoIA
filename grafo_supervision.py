"""CORE 32 y Gate 2: pruebo una pausa antes de decidir sobre un prompt propuesto."""

import sys
from typing import TypedDict

from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import interrupt, Command


# Esta es la huella de la versión propuesta en registro_prompts.py.
HUELLA_PROPUESTA = "48a02d46fa69"


class EstadoDespliegue(TypedDict):
    huella_nueva: str
    aprobado: bool


def proponer(estado: EstadoDespliegue):
    """Dejo identificada la versión que quiero revisar."""
    print("Propongo la versión", estado["huella_nueva"])
    return {}


def supervisar(estado: EstadoDespliegue):
    """Detengo el grafo hasta recibir la decisión de aprobación o rechazo."""
    decision = interrupt({
        "motivo": "aprobar nueva versión del prompt RAG de SIGRA",
        "huella_propuesta": estado["huella_nueva"],
    })
    return {"aprobado": decision}


def aplicar(estado: EstadoDespliegue):
    """Muestro el resultado de la decisión sin cambiar el prompt activo."""
    if estado["aprobado"]:
        print("Aprobada para activación:", estado["huella_nueva"])
    else:
        print("Rechazada: mantengo el prompt anterior.")
    return {}


# Conecto los tres pasos que recorre mi decisión.
grafo = StateGraph(EstadoDespliegue)
grafo.add_node("proponer", proponer)
grafo.add_node("supervisar", supervisar)
grafo.add_node("aplicar", aplicar)
grafo.add_edge(START, "proponer")
grafo.add_edge("proponer", "supervisar")
grafo.add_edge("supervisar", "aplicar")
grafo.add_edge("aplicar", END)

# Guardo temporalmente el estado para poder continuar después de interrupt().
app_despliegue = grafo.compile(checkpointer=InMemorySaver())


def demostrar(config, aprobar):
    """Compruebo los dos caminos con decisiones fijadas para la prueba."""
    primera = app_despliegue.invoke(
        {"huella_nueva": HUELLA_PROPUESTA, "aprobado": False},
        config=config,
    )
    snapshot = app_despliegue.get_state(config)

    assert "__interrupt__" in primera
    assert snapshot.next == ("supervisar",)
    assert snapshot.interrupts[0].value["huella_propuesta"] == HUELLA_PROPUESTA

    print("Pendiente:", snapshot.interrupts[0].value)

    final = app_despliegue.invoke(
        Command(resume=aprobar),
        config=config,
    )
    assert final["aprobado"] is aprobar
    print("Decisión final:", final)


def demostrar_decision_humana():
    """Pauso el grafo y decido personalmente en la terminal."""
    config = {
        "configurable": {
            "thread_id": "sigra-decision-humana-gate2"
        }
    }

    primera = app_despliegue.invoke(
        {"huella_nueva": HUELLA_PROPUESTA, "aprobado": False},
        config=config,
    )
    snapshot = app_despliegue.get_state(config)

    assert "__interrupt__" in primera
    assert snapshot.next == ("supervisar",)
    assert snapshot.interrupts[0].value["huella_propuesta"] == HUELLA_PROPUESTA

    print("Decisión pendiente:", snapshot.interrupts[0].value)

    while True:
        respuesta = input(
            "¿Apruebo esta versión del prompt? (s/n): "
        ).strip().lower()

        if respuesta in {"s", "n"}:
            break

        print("Escribo s para aprobar o n para rechazar.")

    decision = respuesta == "s"
    final = app_despliegue.invoke(
        Command(resume=decision),
        config=config,
    )

    assert final["aprobado"] is decision
    print("Mi decisión aplicada al grafo:", final)
    print("Esta prueba no modifica el prompt activo ni despliega cambios.")


if __name__ == "__main__":
    if len(HUELLA_PROPUESTA) != 12 or any(
        caracter not in "0123456789abcdef"
        for caracter in HUELLA_PROPUESTA
    ):
        raise SystemExit("Primero reviso la huella propuesta.")

    if "--interactivo" in sys.argv:
        demostrar_decision_humana()
    else:
        demostrar(
            {"configurable": {"thread_id": "sigra-aprobacion-core32"}},
            True,
        )
        demostrar(
            {"configurable": {"thread_id": "sigra-rechazo-core32"}},
            False,
        )
        print("El grafo no cambia el prompt activo ni despliega a producción.")