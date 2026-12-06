"""API FastAPI con contrato y errores HTTP uniformes."""
import os
import logging
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException
from pydantic import BaseModel, ConfigDict, Field
from sigra_m3.motor import consultar

class Consulta(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra='forbid')
    pregunta: str = Field(min_length=3, max_length=500, strict=True)
    curso: int = Field(ge=1, le=8, strict=True)
    k: int = Field(default=3, ge=1, le=5, strict=True)

class Respuesta(BaseModel):
    respuesta: str = Field(min_length=1)
    fuentes: list[str]
    trace_id: str = Field(min_length=8)
    latencia_ms: float = Field(ge=0)
    modo: str
    formato: str
    uso: dict | None = None

class ErrorRespuesta(BaseModel):
    codigo: str
    mensaje: str


ERRORES_HTTP = {
    404: {"model": ErrorRespuesta,
          "description": "Ruta no encontrada"},
    405: {"model": ErrorRespuesta,
          "description": "Metodo no permitido"},
    500: {"model": ErrorRespuesta,
          "description": "Error interno"},
}

app = FastAPI(
    title="SIGRA - laboratorio módulo 3",
    version="0.1.0",
    responses=ERRORES_HTTP
)

def error(status, codigo, mensaje, headers=None):
    return JSONResponse(status_code=status, content={'codigo':codigo,'mensaje':mensaje}, headers=headers)

@app.exception_handler(RequestValidationError)
async def validar(request, exc):
    return error(422,'entrada_invalida','Revise pregunta (3–500), curso (1–8) y k (1–5).')

@app.exception_handler(HTTPException)
async def http_error(request, exc):
    return error(exc.status_code,{404:'no_encontrado',405:'metodo_no_permitido'}.get(exc.status_code,'error_http'),'Solicitud no disponible.',exc.headers)

def error_interno(exc):
    logging.getLogger("sigra").error(
        "error_interno tipo=%s", type(exc).__name__
    )
    return error(
        500,
        "error_interno",
        "Ocurrio un error interno."
    )


@app.exception_handler(Exception)
async def manejar_error_interno(request, exc):
    return error_interno(exc)


@app.get('/salud')
def salud():
    return {'estado':'ok','modo':os.getenv('SIGRA_MODO','simulado'),'formato':os.getenv('SIGRA_FORMATO','directo')}

@app.post(
    "/consultas_v2",
    response_model=Respuesta,
    responses={
        422: {
            "model": ErrorRespuesta,
            "description": "Entrada invalida"
        },
        503: {
            "model": ErrorRespuesta,
            "description": "Motor no disponible"
        },
    }
)
def consulta(datos: Consulta):
    try:
        return Respuesta.model_validate(consultar(datos.pregunta,datos.k,os.getenv('SIGRA_MODO','simulado'),os.getenv('SIGRA_FORMATO','directo')))
    except RuntimeError as exc:
        logging.getLogger('sigra').error('fallo_consulta tipo=%s',type(exc).__name__)
        return error(503,'motor_no_disponible','No fue posible procesar la consulta.')
    except Exception as exc:
        return error_interno(exc)
