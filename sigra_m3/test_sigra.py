from fastapi.testclient import TestClient
import pytest
from sigra_m3.api import app, Consulta, Respuesta
from sigra_m3.escenarios import ESCENARIOS, comprobar
from sigra_m3.motor import recuperar_simulado, generar_simulado

@pytest.fixture(autouse=True)
def entorno(monkeypatch):
    monkeypatch.setenv('SIGRA_MODO','simulado')
    monkeypatch.setenv('SIGRA_FORMATO','directo')

@pytest.mark.parametrize('caso',ESCENARIOS,ids=[c['id'] for c in ESCENARIOS])
def test_http(caso):
    r=TestClient(app).request(caso['metodo'],caso['ruta'],json=caso['datos'])
    comprobar(caso,r.status_code,r.json())

def test_recuperacion():
    assert recuperar_simulado('FRACCIÓN equivalente')[0][0]=='fracciones.md'
    assert recuperar_simulado('capital de Marte')==[]

def test_generacion():
    d=recuperar_simulado('promedio')
    a,fa=generar_simulado(d,'directo'); b,fb=generar_simulado(d,'pista')
    assert b=='Pista: '+a and fa==fb==['promedio.md']

def test_no_motor_si_invalido(monkeypatch):
    def prohibido(*a,**k): pytest.fail('No debe invocar el motor')
    monkeypatch.setattr('sigra_m3.api.consultar',prohibido)
    assert TestClient(app).post('/consultas_v2',json={'pregunta':'','curso':5}).status_code==422

def test_fallo_motor_controlado(monkeypatch):
    def falla(*a,**k): raise RuntimeError('secreto sintético')
    monkeypatch.setattr('sigra_m3.api.consultar',falla)
    r=TestClient(app).post('/consultas_v2',json={'pregunta':'promedio','curso':5})
    assert r.status_code==503 and 'secreto' not in r.text

def test_verificador_detecta_error():
    with pytest.raises(AssertionError): comprobar(ESCENARIOS[0],500,{})
