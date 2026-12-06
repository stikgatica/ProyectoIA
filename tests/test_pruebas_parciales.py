"""Pruebas aisladas de componentes SIGRA - Bloque 39."""

import json
from io import BytesIO
from urllib.error import HTTPError, URLError

from fastapi.testclient import TestClient

import interfaz.main as proxy

from sigra_m3.motor import generar_simulado


ENTRADA = {
    "pregunta": "Como calculo el promedio?",
    "curso": 5,
    "k": 3
}

SALIDA = {
    "respuesta": "Respuesta sintetica [1]",
    "fuentes": ["prueba.md"],
    "trace_id": "trace-prueba-001",
    "latencia_ms": 0.5,
    "modo": "simulado",
    "formato": "directo",
    "uso": None
}


class RespuestaSimulada(BytesIO):

    def __init__(self, contenido, estado=200):
        super().__init__(
            json.dumps(contenido).encode("utf-8")
        )
        self.status = estado


def test_generacion_aislada():

    documentos = [
        ("prueba.md", "Contenido sintetico")
    ]

    respuesta, fuentes = generar_simulado(
        documentos, "directo"
    )

    assert respuesta == "Contenido sintetico [1]"
    assert fuentes == ["prueba.md"]


def test_generacion_pista_aislada():

    documentos = [
        ("prueba.md", "Contenido sintetico")
    ]

    respuesta, fuentes = generar_simulado(
        documentos, "pista"
    )

    assert respuesta == "Pista: Contenido sintetico [1]"
    assert fuentes == ["prueba.md"]


def test_generacion_sin_documentos():

    respuesta, fuentes = generar_simulado([], "directo")

    assert "No tengo" in respuesta
    assert fuentes == []


def test_proxy_reenvia_contrato(monkeypatch):

    monkeypatch.setattr(
        proxy, "API_URL", "http://api:8000"
    )

    def simular(solicitud, timeout):

        assert solicitud.full_url == (
            "http://api:8000/consultas_v2"
        )

        assert solicitud.get_method() == "POST"
        assert solicitud.get_header(
            "Content-type"
        ) == "application/json"

        assert json.loads(solicitud.data) == ENTRADA
        assert timeout == 10

        return RespuestaSimulada(SALIDA)

    monkeypatch.setattr(proxy, "urlopen", simular)

    r = TestClient(proxy.app).post(
        "/consultar", json=ENTRADA
    )

    assert r.status_code == 200
    assert r.json() == SALIDA


def test_proxy_conserva_error_422(monkeypatch):

    error = {
        "codigo": "entrada_invalida",
        "mensaje": "Revise el curso."
    }

    def simular(solicitud, timeout):

        raise HTTPError(
            solicitud.full_url,
            422,
            "Entrada invalida",
            {},
            BytesIO(json.dumps(error).encode("utf-8"))
        )

    monkeypatch.setattr(proxy, "urlopen", simular)

    entrada = {**ENTRADA, "curso": 9}

    r = TestClient(proxy.app).post(
        "/consultar", json=entrada
    )

    assert r.status_code == 422
    assert r.json() == error


def test_proxy_api_no_disponible(monkeypatch):

    def simular(solicitud, timeout):
        raise URLError("detalle interno sintetico")

    monkeypatch.setattr(proxy, "urlopen", simular)

    r = TestClient(proxy.app).post(
        "/consultar", json=ENTRADA
    )

    assert r.status_code == 503

    assert r.json()["codigo"] == "api_no_disponible"

    assert "detalle interno" not in r.text
