"""Suite de validacion HTTP de SIGRA - CORE 36."""

import pytest
from fastapi.testclient import TestClient

from casos import CASOS, ejecutar_caso
from servicio.main import app

cliente = TestClient(app, raise_server_exceptions=False)


@pytest.fixture(autouse=True)
def entorno(monkeypatch):
    monkeypatch.setenv("SIGRA_MODO", "simulado")
    monkeypatch.setenv("SIGRA_FORMATO", "directo")


@pytest.mark.parametrize("caso", CASOS, ids=[c["id"] for c in CASOS])
def test_caso(caso):
    ok, estado, cuerpo = ejecutar_caso(cliente, caso)
    assert ok, (
        f"{caso['id']}: esperado {caso['estado']} con "
        f"{caso['contiene']!r}, obtenido {estado}: {cuerpo[:80]}"
    )


def test_error_500_sin_detalles(monkeypatch):
    def falla(*args, **kwargs):
        raise ValueError("detalle interno sintetico")

    monkeypatch.setattr("sigra_m3.api.consultar", falla)

    r = cliente.post(
        "/consultas_v2",
        json={"pregunta": "promedio", "curso": 5, "k": 3}
    )

    assert r.status_code == 500
    assert r.json()["codigo"] == "error_interno"
    assert "detalle interno sintetico" not in r.text
    assert "mensaje" in r.json()


def test_ca06_curso_invalido_no_invoca_motor(monkeypatch):
    llamadas = []

    def motor_controlado(*args, **kwargs):
        llamadas.append(1)
        pytest.fail("Una entrada invalida no debe invocar el motor")

    monkeypatch.setattr(
        "sigra_m3.api.consultar",
        motor_controlado
    )

    r = cliente.post(
        "/consultas_v2",
        json={
            "pregunta": "promedio",
            "curso": 9,
            "k": 3
        }
    )

    assert r.status_code == 422
    assert r.json()["codigo"] == "entrada_invalida"
    assert len(llamadas) == 0
