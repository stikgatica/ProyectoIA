# Bloque 35 - Endpoints con FastAPI

## Objetivo
Exponer las funcionalidades de SIGRA mediante HTTP.

## Implementación
- FastAPI para recibir solicitudes.
- Pydantic para validar entradas y salidas.
- Uvicorn como servidor.
- Motor simulado independiente de la API.
- Manejo controlado de errores.

## Endpoints
- GET /salud
- POST /consultas_v2

## Resultados observados
- Swagger disponible en el puerto 8001.
- Consulta matemática válida: HTTP 200.
- Curso escrito como texto: HTTP 422.
- Fuente asociada: fracciones.md.
- Latencia de procesamiento: 0,07 ms.
- Identificador trace_id generado.
- Modo simulado sin consumo de Gemini.

## Decisiones técnicas
Se mantiene la validación estricta del curso.
La futura interfaz utilizará un menú desplegable.
Se utiliza el puerto 8001 para evitar conflictos
con la API desarrollada durante las clases.

## Limitaciones
El motor utiliza respuestas simuladas.
La integración con el RAG real está pendiente.
La latencia no representa el flujo completo.

## Evidencias
- evidencias/bloque35_consulta_valida.txt
- evidencias/bloque35_consulta_invalida.txt
