"""Interfaz web de SIGRA - CORE 38."""

import os
import json

from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

from fastapi import FastAPI
from fastapi.responses import HTMLResponse, JSONResponse

app = FastAPI(title="Interfaz SIGRA")

BASE = Path(__file__).resolve().parent

API_URL = os.getenv(
    "API_URL",
    "http://api:8000"
).rstrip("/")


@app.get("/", response_class=HTMLResponse)
def inicio():
    return (BASE / "index.html").read_text(
        encoding="utf-8"
    )


@app.get("/salud")
def salud():
    return {
        "estado": "ok",
        "servicio": "interfaz"
    }


@app.post("/consultar")
def consultar(datos: dict):

    solicitud = Request(
        API_URL + "/consultas_v2",
        data=json.dumps(datos).encode("utf-8"),
        headers={
            "Content-Type": "application/json"
        },
        method="POST"
    )

    try:
        with urlopen(solicitud, timeout=10) as respuesta:

            return JSONResponse(
                content=json.loads(respuesta.read()),
                status_code=respuesta.status
            )

    except HTTPError as error:

        return JSONResponse(
            content=json.loads(error.read()),
            status_code=error.code
        )

    except (URLError, TimeoutError):

        return JSONResponse(
            status_code=503,
            content={
                "codigo": "api_no_disponible",
                "mensaje": "No se pudo conectar con SIGRA."
            }
        )
