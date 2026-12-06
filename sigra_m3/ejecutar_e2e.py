"""Cliente externo. Ejecuta escenarios HTTP y guarda resultados reales."""
import argparse
import json
import time
from pathlib import Path
import httpx
from sigra_m3.escenarios import ESCENARIOS, comprobar

def ejecutar(url, casos=ESCENARIOS):
    filas=[]
    with httpx.Client(base_url=url,timeout=45) as c:
        for caso in casos:
            t=time.perf_counter(); fila={'id':caso['id'],'metodo':caso['metodo'],'ruta':caso['ruta'],'estado_esperado':caso['estado']}
            try:
                r=c.request(caso['metodo'],caso['ruta'],json=caso['datos'])
                fila.update(estado_real=r.status_code,respuesta=r.json())
                comprobar(caso,r.status_code,r.json()); fila['ok']=True
            except Exception as e:
                fila.update(ok=False,error=str(e))
            fila['http_ms']=round((time.perf_counter()-t)*1000,3); filas.append(fila)
    return filas

def main():
    p=argparse.ArgumentParser();p.add_argument('--url',default='http://127.0.0.1:8000');p.add_argument('--salida',default='sigra_m3/evidencias/http.json');p.add_argument('--falla-controlada',action='store_true');a=p.parse_args()
    casos=[dict(c) for c in ESCENARIOS]
    if a.falla_controlada: casos[0]['estado']=201
    filas=ejecutar(a.url,casos); path=Path(a.salida);path.parent.mkdir(parents=True,exist_ok=True);path.write_text(json.dumps(filas,ensure_ascii=False,indent=2),encoding='utf-8')
    for f in filas: print(f"{f['id']}: {'OK' if f['ok'] else 'FALLO'} | esperado={f['estado_esperado']} real={f.get('estado_real')}" )
    return int(not all(f['ok'] for f in filas))
if __name__=='__main__': raise SystemExit(main())
