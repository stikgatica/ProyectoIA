"""CORE 32: demuestro una pausa real antes de aprobar un prompt propuesto."""
from typing import TypedDict

from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import interrupt, Command

# Huella "Última registrada (propuesta)" del Paso 1. La verifico antes de correr.
HUELLA_PROPUESTA = "48a02d46fa69"


class EstadoDespliegue(TypedDict):
    huella_nueva: str
    aprobado: bool


def proponer(estado: EstadoDespliegue):
    """Dejo la huella nueva en el estado antes de pedir una decisión."""
    print("Propongo la versión", estado["huella_nueva"])
    return {}


def supervisar(estado: EstadoDespliegue):
    """Pauso la ejecución hasta recibir una decisión humana explícita."""
    decision = interrupt({
        "motivo": "aprobar nueva versión del prompt RAG de SIGRA",
        "huella_propuesta": estado["huella_nueva"],
    })
    return {"aprobado": decision}


def aplicar(estado: EstadoDespliegue):
    """Muestro ambos caminos; esta demostración no modifica producción."""
    if estado["aprobado"]:
        print("Aprobada para activación:", estado["huella_nueva"])
    else:
        print("Rechazada: mantengo el prompt anterior.")
    return {}


grafo = StateGraph(EstadoDespliegue)
grafo.add_node("proponer", proponer)
grafo.add_node("supervisar", supervisar)
grafo.add_node("aplicar", aplicar)
grafo.add_edge(START, "proponer")
grafo.add_edge("proponer", "supervisar")
grafo.add_edge("supervisar", "aplicar")
grafo.add_edge("aplicar", END)
app_despliegue = grafo.compile(checkpointer=InMemorySaver())


def demostrar(config, aprobar):
    """Compruebo la pausa, inspecciono la huella y reanudo con True o False."""
    primera = app_despliegue.invoke(
        {"huella_nueva": HUELLA_PROPUESTA, "aprobado": False}, config=config,
    )
    snapshot = app_despliegue.get_state(config)
    assert "__interrupt__" in primera
    assert snapshot.next == ("supervisar",)
    assert snapshot.interrupts[0].value["huella_propuesta"] == HUELLA_PROPUESTA
    print("Pendiente:", snapshot.interrupts[0].value)
    # En el producto real esta decisión vendría de una persona en una interfaz.
    final = app_despliegue.invoke(Command(resume=aprobar), config=config)
    assert final["aprobado"] is aprobar
    print("Decisión final:", final)


if __name__ == "__main__":
    if len(HUELLA_PROPUESTA) != 12 or any(c not in "0123456789abcdef" for c in HUELLA_PROPUESTA):
        raise SystemExit("Primero copio en HUELLA_PROPUESTA la huella de 12 caracteres del Paso 1.")
    demostrar({"configurable": {"thread_id": "sigra-aprobacion-core32"}}, True)
    demostrar({"configurable": {"thread_id": "sigra-rechazo-core32"}}, False)
    print("El grafo no cambia el prompt activo ni despliega a producción.")
