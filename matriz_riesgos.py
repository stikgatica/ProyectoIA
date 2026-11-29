"""CORE 32: priorizo riesgos concretos de SIGRA y señalo supervisión pendiente."""


def puntaje_riesgo(probabilidad, impacto):
    return probabilidad * impacto


def categoria_riesgo(puntaje):
    if puntaje >= 15:
        return "CRITICO"
    if puntaje >= 9:
        return "ALTO"
    if puntaje >= 4:
        return "MEDIO"
    return "BAJO"


def esta_en_el_limite(probabilidad, impacto):
    """Reviso si mover un punto cambia la categoría estimada."""
    actual = categoria_riesgo(puntaje_riesgo(probabilidad, impacto))
    vecinos = [
        (probabilidad + 1, impacto), (probabilidad - 1, impacto),
        (probabilidad, impacto + 1), (probabilidad, impacto - 1),
    ]
    for p2, i2 in vecinos:
        if 1 <= p2 <= 5 and 1 <= i2 <= 5:
            if categoria_riesgo(puntaje_riesgo(p2, i2)) != actual:
                return True
    return False


# Las cifras son estimaciones para revisar, no estadísticas medidas en producción.
mis_riesgos = [
    {
        "riesgo": "Texto malicioso recuperado intenta cambiar las instrucciones de SIGRA",
        "probabilidad": 4, "impacto": 4,
        "mitigacion": "Filtro de patrones y separación de roles en src/logging_rag_sigra.py (Bloque 31).",
    },
    {
        "riesgo": "Una traza del agente guarda mensajes con datos de un estudiante",
        "probabilidad": 4, "impacto": 5,
        "mitigacion": "El RAG nuevo registra longitudes en vez de preguntas (Bloque 31); falta reducir el contenido de trazas_agente.jsonl.",
    },
    {
        "riesgo": "Una respuesta cita fragmentos recuperados poco pertinentes",
        "probabilidad": 4, "impacto": 3,
        "mitigacion": "Prompt con citas y abstención, comprobado en el Bloque 26; falta criterio automático de pertinencia.",
    },
    {
        "riesgo": "El corpus cambia pero la consulta usa un índice antiguo",
        "probabilidad": 3, "impacto": 3,
        "mitigacion": "Verifiqué la actualización incremental de SIGRA: sin cambios no duplicó fragmentos; al añadir y retirar un documento temporal, el índice pasó de 5 a 6 y volvió a 5 (Gate 2).",
    },
    {
        "riesgo": "Ejemplos de clasificación insuficientes generalizan mal en un tuning futuro",
        "probabilidad": 2, "impacto": 3,
        "mitigacion": "Doce ejemplos balanceados y validador estructural (Bloque 29); no se ha entrenado un modelo.",
    },
]

# Este campo se documenta aparte del diccionario de cuatro claves del ejemplo del curso.
# Son decisiones humanas propuestas; no afirmo que SIGRA ya las automatice.
supervision_propuesta = {
    "Texto malicioso recuperado intenta cambiar las instrucciones de SIGRA":
        "Revisar el fragmento marcado antes de permitir una respuesta basada en él.",
    "Una traza del agente guarda mensajes con datos de un estudiante":
        "Revisar y autorizar qué se registra antes de habilitar trazas con estudiantes reales.",
    "Una respuesta cita fragmentos recuperados poco pertinentes":
        "Revisar una muestra de respuestas y sus citas antes de publicar una nueva configuración RAG.",
    "El corpus cambia pero la consulta usa un índice antiguo":
        "Revisar las fuentes, los conteos y una consulta de prueba antes de publicar una actualización del índice.",
}


def main():
    if len(mis_riesgos) < 5:
        raise ValueError("La actividad pide al menos cinco riesgos.")
    for riesgo in mis_riesgos:
        p, i = riesgo["probabilidad"], riesgo["impacto"]
        if not (isinstance(p, int) and isinstance(i, int) and 1 <= p <= 5 and 1 <= i <= 5):
            raise ValueError("Probabilidad e impacto deben ser enteros entre 1 y 5.")
        riesgo["puntaje"] = puntaje_riesgo(p, i)
        riesgo["categoria"] = categoria_riesgo(riesgo["puntaje"])
        riesgo["al_limite"] = esta_en_el_limite(p, i)
        if riesgo["categoria"] in {"ALTO", "CRITICO"} and riesgo["riesgo"] not in supervision_propuesta:
            raise ValueError("Falta un punto de supervisión para un riesgo alto o crítico.")
    for riesgo in sorted(mis_riesgos, key=lambda r: -r["puntaje"]):
        print(f"{riesgo['categoria']:8} ({riesgo['puntaje']:2}) - {riesgo['riesgo']}")
        print("  Mitigación:", riesgo["mitigacion"])
        if riesgo["al_limite"]:
            print("  [AL LIMITE] revisar estimación con otra persona")
        if riesgo["riesgo"] in supervision_propuesta:
            print("  Supervisión propuesta:", supervision_propuesta[riesgo["riesgo"]])
    print("Riesgos:", len(mis_riesgos))


if __name__ == "__main__":
    main()
