"""Tabla de casos HTTP de SIGRA - CORE 36."""

RUTA = "/consultas_v2"


def consulta(pregunta, curso=5, k=3):
    return {
        "pregunta": pregunta,
        "curso": curso,
        "k": k
    }


CASOS = [
    {
        "id": "V-01",
        "descripcion": "CA-01 y CA-03: fracciones equivalentes",
        "metodo": "POST",
        "ruta": RUTA,
        "json": consulta("¿Cómo obtengo una fracción equivalente?"),
        "estado": 200,
        "contiene": "fracciones.md"
    },
    {
        "id": "V-02",
        "descripcion": "Consulta sobre perimetro",
        "metodo": "POST",
        "ruta": RUTA,
        "json": consulta("¿Cómo calculo el perímetro?", 6),
        "estado": 200,
        "contiene": "perimetro.md"
    },
    {
        "id": "V-03",
        "descripcion": "Consulta sobre promedio",
        "metodo": "POST",
        "ruta": RUTA,
        "json": consulta("¿Cómo calculo el promedio?", 7),
        "estado": 200,
        "contiene": "promedio.md"
    },
    {
        "id": "V-04",
        "descripcion": "CA-04: consulta sin cobertura",
        "metodo": "POST",
        "ruta": RUTA,
        "json": consulta("¿Cuál es la capital de Japón?"),
        "estado": 200,
        "contiene": "No tengo información suficiente"
    },
    {
        "id": "V-05",
        "descripcion": "Comprobacion de salud",
        "metodo": "GET",
        "ruta": "/salud",
        "estado": 200,
        "contiene": '"estado":"ok"'
    },
    {
        "id": "V-06",
        "descripcion": "Curso y k en limite inferior",
        "metodo": "POST",
        "ruta": RUTA,
        "json": consulta("   promedio   ", 1, 1),
        "estado": 200,
        "contiene": "promedio.md"
    },
    {
        "id": "I-01",
        "descripcion": "Falta campo obligatorio pregunta",
        "metodo": "POST",
        "ruta": RUTA,
        "json": {"curso": 5},
        "estado": 422,
        "contiene": "entrada_invalida"
    },
    {
        "id": "I-02",
        "descripcion": "CA-02 y CA-06: pregunta vacia",
        "metodo": "POST",
        "ruta": RUTA,
        "json": consulta(""),
        "estado": 422,
        "contiene": "entrada_invalida"
    },
    {
        "id": "I-03",
        "descripcion": "Pregunta solo con espacios",
        "metodo": "POST",
        "ruta": RUTA,
        "json": consulta("   "),
        "estado": 422,
        "contiene": "entrada_invalida"
    },
    {
        "id": "I-04",
        "descripcion": "Pregunta de 501 caracteres",
        "metodo": "POST",
        "ruta": RUTA,
        "json": consulta("a" * 501),
        "estado": 422,
        "contiene": "entrada_invalida"
    },
    {
        "id": "I-05",
        "descripcion": "Pregunta de tipo numerico",
        "metodo": "POST",
        "ruta": RUTA,
        "json": consulta(123),
        "estado": 422,
        "contiene": "entrada_invalida"
    },
    {
        "id": "I-06",
        "descripcion": "CA-02: curso superior a 8",
        "metodo": "POST",
        "ruta": RUTA,
        "json": consulta("promedio", 9),
        "estado": 422,
        "contiene": "entrada_invalida"
    },
    {
        "id": "I-07",
        "descripcion": "CA-02: curso enviado como texto",
        "metodo": "POST",
        "ruta": RUTA,
        "json": consulta("promedio", "quinto"),
        "estado": 422,
        "contiene": "entrada_invalida"
    },
    {
        "id": "I-08",
        "descripcion": "CA-02: k superior a 5",
        "metodo": "POST",
        "ruta": RUTA,
        "json": consulta("promedio", 5, 6),
        "estado": 422,
        "contiene": "entrada_invalida"
    },
    {
        "id": "I-09",
        "descripcion": "Cuerpo JSON mal formado",
        "metodo": "POST",
        "ruta": RUTA,
        "contenido": '{"pregunta":',
        "estado": 422,
        "contiene": "entrada_invalida"
    },
    {
        "id": "I-10",
        "descripcion": "Metodo HTTP no permitido",
        "metodo": "GET",
        "ruta": RUTA,
        "estado": 405,
        "contiene": "metodo_no_permitido"
    },
    {
        "id": "I-11",
        "descripcion": "Ruta inexistente",
        "metodo": "GET",
        "ruta": "/no-existe",
        "estado": 404,
        "contiene": "no_encontrado"
    },
    {
        "id": "I-12",
        "descripcion": "CA-02: curso inferior a 1",
        "metodo": "POST",
        "ruta": RUTA,
        "json": consulta("promedio", 0),
        "estado": 422,
        "contiene": "entrada_invalida"
    },
    {
        "id": "I-13",
        "descripcion": "k inferior a 1",
        "metodo": "POST",
        "ruta": RUTA,
        "json": consulta("promedio", 5, 0),
        "estado": 422,
        "contiene": "entrada_invalida"
    }
]


def ejecutar_caso(cliente, caso):
    """Envia el caso con cualquier cliente que tenga .request()."""
    if "contenido" in caso:
        r = cliente.request(
            caso["metodo"],
            caso["ruta"],
            content=caso["contenido"],
            headers={"Content-Type": "application/json"},
        )
    else:
        r = cliente.request(
            caso["metodo"], caso["ruta"], json=caso.get("json")
        )

    ok = r.status_code == caso["estado"] and caso["contiene"] in r.text
    return ok, r.status_code, r.text
