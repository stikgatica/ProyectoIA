"""Adaptador al RAG Gate 2 y doble de prueba determinista (sin llamadas externas)."""
import os
import re
import time
import uuid
import unicodedata
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
CORPUS = {
    'fracciones': ('fracciones.md', 'Multiplico o divido numerador y denominador por el mismo número distinto de cero. Por ejemplo, 2/3 y 4/6 son equivalentes.'),
    'perimetro': ('perimetro.md', 'Sumo dos veces el largo y dos veces el ancho. Si mide 5 cm y 3 cm, el perímetro es 16 cm.'),
    'promedio': ('promedio.md', 'Sumo todos los datos y divido por la cantidad de datos. Para 4, 6 y 8 el promedio es 6.'),
    'memoria': ('memoria.md', 'Los historiales se separan por session_id. Al cerrar el proceso, la memoria se pierde.'),
    'herramientas': ('herramientas.md', 'evaluar_respuesta recibe el código del ejercicio y la respuesta literal.'),
}

def normalizar(texto):
    return ''.join(c for c in unicodedata.normalize('NFD', texto.casefold()) if not unicodedata.combining(c))

def recuperar_simulado(pregunta):
    q = normalizar(pregunta)
    claves = {'fracciones': r'fracci[oó]n|fracciones', 'perimetro': r'perimetro', 'promedio': r'promedio', 'memoria': r'memoria', 'herramientas': r'evaluar_respuesta|herramienta'}
    return [(fuente, texto) for tema, (fuente, texto) in CORPUS.items() if re.search(claves[tema], q)]

def generar_simulado(documentos, formato):
    if not documentos:
        return 'No tengo información suficiente en el contexto disponible.', []
    prefijo = 'Pista: ' if formato == 'pista' else ''
    return prefijo + ' '.join(f'{texto} [{i}]' for i, (_, texto) in enumerate(documentos, 1)), [f for f, _ in documentos]

def consultar(pregunta, k, modo, formato):
    inicio = time.perf_counter()
    if modo == 'simulado':
        respuesta, fuentes = generar_simulado(recuperar_simulado(pregunta)[:k], formato)
        return dict(respuesta=respuesta, fuentes=fuentes, trace_id='trace-'+uuid.uuid4().hex,
                    latencia_ms=round((time.perf_counter()-inicio)*1000, 3), modo=modo, formato=formato, uso=None)
    if modo != 'real':
        raise ValueError('Modo no admitido')
    # Se reutiliza exactamente el servicio del Gate 2; no se recalcula el índice.
    from dotenv import load_dotenv
    from src.gate2_sigra import abrir_indice, consulta
    from src.rag_sigra_practica import INDICE
    from src import logging_rag_sigra as logs
    from langchain_google_genai import ChatGoogleGenerativeAI
    load_dotenv(BASE / '.env')
    if not (INDICE / 'chroma.sqlite3').is_file():
        raise RuntimeError('Índice del Gate 2 no disponible')
    if not (os.getenv('GEMINI_API_KEY') or os.getenv('GOOGLE_API_KEY')):
        raise RuntimeError('Credencial local no disponible')
    logs.configurar_logger(BASE / 'gate2_sigra_local.jsonl')
    store = abrir_indice()
    modelo = ChatGoogleGenerativeAI(model=os.getenv('GEMINI_MODEL', 'gemini-3.1-flash-lite'), temperature=0)
    r = consulta(pregunta, store, modelo, k=k, modo='real')
    return dict(respuesta=r['respuesta'], fuentes=list(r['citas'].values()), trace_id=r['trace_id'],
                latencia_ms=r['latencia_ms'], modo=modo, formato='prompt_gate2', uso=r['uso'])
