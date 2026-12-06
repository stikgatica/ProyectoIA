# Registro de ejecución completa - SIGRA

<!-- AUTO:INICIO -->

| Dato | Valor |
|---|---|
| Fecha UTC | 2026-12-06T23:20:23.142966+00:00 |
| Commit del código | df30c3504cf811dcff58e25a46f1b984ccb14f6a (sin cambios) |
| Docker | Docker version 29.10.1, build c48360f |
| Docker Compose | Docker Compose version v5.8.1 |
| Formato | directo |

### Componentes

| Componente | Modo |
|---|---|
| Interfaz | real |
| API FastAPI | real |
| Transporte HTTP | real |
| Recuperación | simulado |
| Modelo | simulado |

### Resultados

Escenarios: 2 de 2 cumplidos

| ID | Escenario | Resultado |
|---|---|---|
| E-01 | Fracciones equivalentes | pasa |
| E-02 | Consulta sin cobertura | pasa |

Pruebas automáticas: 119 pasan, 0 fallan

### Trazabilidad y tiempos

| Caso | HTTP | Motor ms | HTTP ms | Traza | Fuentes |
|---|---|---|---|---|---|
| E-01 | 200 | 0.05 | 10.195 | trace-5df7f005bb18457f816ebb2fb9c14d94 | fracciones.md |
| E-02 | 200 | 0.036 | 4.985 | trace-ede8214fccfa4077bef598e060b4f88b | Ninguna |

Datos completos: [Registro JSON](registro_ejecucion_datos.json).

Motor simulado deliberadamente; sin respaldo automático.

Los archivos pendientes del CORE 34 no intervienen en la ejecución.

<!-- AUTO:FIN -->

## Qué se observó

Las consultas recorrieron correctamente la interfaz, la API y el motor simulado. Se observó que la latencia HTTP es superior a la latencia interna del motor debido al transporte y procesamiento adicional. La consulta sin cobertura devolvió una respuesta controlada sin inventar fuentes. El cambio a formato pista conservó el contenido matemático, aunque únicamente modificó su presentación.

## Qué no se probó

No se probó el modelo real de Gemini ni la recuperación mediante el índice vectorial del Gate 2 durante esta ejecución. Se utilizó deliberadamente el modelo simulado y un corpus local determinista, sin activar un componente de respaldo automático. Tampoco se evaluó la efectividad pedagógica de las respuestas en estudiantes reales.

## Siguiente paso

Construir una matriz de pruebas que relacione los criterios de aceptación de SIGRA con escenarios normales, inválidos y casos de borde, identificando los requisitos que todavía no cuentan con evidencia suficiente.
