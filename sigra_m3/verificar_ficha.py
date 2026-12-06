"""Verificación estructural propia de los bloques 33 y 34 (no oficial)."""
import json
from pathlib import Path
p=Path(__file__).with_name('ficha.json'); d=json.loads(p.read_text(encoding='utf-8'))
for k in ('proyecto','problema','usuarios','alcance','exclusiones','arquitectura','requisitos','hitos'):
    assert d.get(k),f'Falta {k}'
ids=[r['id'] for r in d['requisitos']];assert len(ids)==len(set(ids));assert any(x.startswith('RF') for x in ids);assert any(x.startswith('RNF') for x in ids)
for r in d['requisitos']: assert r['descripcion'] and r['criterio'] and r['pruebas'],r['id']
assert any(any(x.startswith('I') for x in r['pruebas']) for r in d['requisitos'])
prev=set()
for h in d['hitos']:
    assert set(h['depende'])<=prev and h['evidencia'];prev.add(h['id'])
print('Ficha: APROBADA estructuralmente. Revisión cruzada humana:',d['revision_cruzada']['estado'])
