# Arquitectura funcional de SIGRA

## Problema
Los estudiantes de enseñanza básica necesitan apoyo
para resolver dudas matemáticas mediante respuestas
comprensibles y fuentes verificables.

## Arquitectura propuesta

```mermaid
flowchart TD
    A[Estudiante o docente] --> B[Interfaz web]
    B --> C[API FastAPI]
    C --> D[Validacion Pydantic]
    D --> E[Adaptador SIGRA]
    E --> F[Motor simulado]
    E --> G[RAG Gate 2]
    G --> H[ChromaDB]
    G --> I[Gemini]
    F --> J[Respuesta estructurada]
    G --> J
    J --> K[Interfaz web]
    K --> A
```

## Alcance
- Consultas de reforzamiento matemático.
- Validación de entradas.
- Recuperación de contenido de práctica.
- Respuestas con fuentes y trazabilidad.
- Demostración local mediante dos servicios.

## Exclusiones
- Datos personales de estudiantes.
- Calificaciones oficiales.
- Cobertura curricular completa.
- Despliegue productivo.

## Decisión técnica
Reutilizo los componentes desarrollados en Gate 2,
manteniendo un motor simulado para realizar pruebas
reproducibles sin consumir la API de Gemini.

## Evidencias
- Ficha funcional: ficha.json
- Verificador: verificar_ficha.py
- Resultado: evidencias/ficha.txt
