"""Matriz de casos HTTP válida para el modo simulado."""
def caso(id, metodo, ruta, datos, estado, contiene=None, fuentes=None):
    return dict(id=id, metodo=metodo, ruta=ruta, datos=datos, estado=estado, contiene=contiene, fuentes=fuentes)
R='/consultas_v2'
ESCENARIOS=[
    caso('V01','POST',R,{'pregunta':'¿Cómo obtengo una fracción equivalente?','curso':5},200,'2/3 y 4/6','fracciones.md'),
    caso('V02','POST',R,{'pregunta':'¿Cómo calculo el perímetro?','curso':6},200,'16 cm','perimetro.md'),
    caso('V03','POST',R,{'pregunta':'¿Cómo calculo el promedio?','curso':7},200,'promedio es 6','promedio.md'),
    caso('V04','POST',R,{'pregunta':'¿Cuál es la capital de Marte?','curso':5},200,'No tengo información suficiente',[]),
    caso('I01','POST',R,{'pregunta':'','curso':5},422,'entrada_invalida'),
    caso('I02','POST',R,{'curso':5},422,'entrada_invalida'),
    caso('I03','POST',R,{'pregunta':'a'*501,'curso':5},422,'entrada_invalida'),
    caso('I04','POST',R,{'pregunta':'promedio','curso':9},422,'entrada_invalida'),
    caso('I05','GET',R,None,405,'metodo_no_permitido'),
    caso('I06','GET','/no-existe',None,404,'no_encontrado'),
    caso('I07','POST',R,{'pregunta':'promedio','curso':'5'},422,'entrada_invalida'),
    caso('B01','POST',R,{'pregunta':'   promedio   ','curso':1,'k':1},200,'promedio es 6','promedio.md'),
]

def comprobar(c, status, body):
    import json
    assert status==c['estado'], f"{c['id']}: esperado {c['estado']}, recibido {status}"
    if c['contiene']:
        assert c['contiene'] in json.dumps(body,ensure_ascii=False), f"{c['id']}: falta fragmento esperado"
    if c['fuentes'] is not None:
        f=body.get('fuentes',[])
        if isinstance(c['fuentes'],list): assert f==c['fuentes'],f"{c['id']}: fuentes inesperadas"
        else: assert c['fuentes'] in f,f"{c['id']}: fuente ausente"
    if status==200:
        from sigra_m3.api import Respuesta
        Respuesta.model_validate(body)
        if body['fuentes']: assert '[1]' in body['respuesta'],f"{c['id']}: falta cita"
