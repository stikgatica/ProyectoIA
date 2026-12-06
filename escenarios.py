"""Escenarios de ejecucion completa - SIGRA."""

import time
import math

import httpx2


URL = "http://127.0.0.1:8081/consultar"

ESCENARIOS = [
    {
        "id": "E-01",
        "descripcion": "Fracciones equivalentes",
        "entrada": {
            "pregunta": "Como obtengo una fraccion equivalente?",
            "curso": 5,
            "k": 3
        },
        "fuentes": ["fracciones.md"],
        "texto_esperado": "2/3 y 4/6 son equivalentes",
        "estado": 200
    },
    {
        "id": "E-02",
        "descripcion": "Consulta sin cobertura",
        "entrada": {
            "pregunta": "Cual es la capital de Marte?",
            "curso": 5,
            "k": 3
        },
        "fuentes": [],
        "texto_esperado": "No tengo información suficiente",
        "estado": 200
    }
]


def ejecutar_escenarios():

    resultados = []

    with httpx2.Client(timeout=15) as cliente:

        for caso in ESCENARIOS:

            inicio = time.perf_counter()

            resultado = {
                "id": caso["id"],
                "descripcion": caso["descripcion"],
                "entrada": caso["entrada"],
                "ruta": URL,
                "metodo": "POST",
                "cumple": False
            }

            try:
                r = cliente.post(
                    URL,
                    json=caso["entrada"]
                )

                tiempo = (
                    time.perf_counter() - inicio
                ) * 1000

                datos = r.json()

                resultado.update({
                    "estado_http": r.status_code,
                    "latencia_http_ms": round(tiempo, 3),
                    "salida": datos
                })

                latencia = datos.get("latencia_ms")

                resultado["cumple"] = (
                    r.status_code == caso["estado"]
                    and datos.get("fuentes") == caso["fuentes"]
                    and caso["texto_esperado"]
                    in datos.get("respuesta", "")
                    and datos.get("modo") == "simulado"
                    and datos.get("formato") == "directo"
                    and bool(datos.get("trace_id"))
                    and isinstance(latencia, (int, float))
                    and math.isfinite(latencia)
                    and latencia >= 0
                    and datos.get("uso") is None
                )

            except Exception as error:

                resultado["error"] = type(error).__name__

            resultados.append(resultado)

    return resultados


if __name__ == "__main__":

    resultados = ejecutar_escenarios()

    for r in resultados:
        estado = "PASA" if r["cumple"] else "FALLA"
        print(estado, r["id"], r["descripcion"])

    aprobados = sum(
        r["cumple"] for r in resultados
    )

    print(
        f"Escenarios: {aprobados} de "
        f"{len(resultados)} cumplidos"
    )

    raise SystemExit(
        0 if aprobados == len(resultados) else 1
    )
