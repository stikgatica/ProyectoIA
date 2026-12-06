# Ficha de Diseño Funcional - SIGRA

Autor: Stik Gatica
Proyecto: Sistema de reforzamiento matemático
Período de planificación: 26/11/2026 al 14/12/2026

## 1. Problema

Los estudiantes de enseñanza básica necesitan apoyo
para resolver dudas matemáticas mediante explicaciones
comprensibles y fuentes verificables.

SIGRA propone un asistente de reforzamiento matemático
que permita realizar consultas y obtener respuestas
fundamentadas en un corpus didáctico.

Usuarios: estudiantes de primero a octavo básico
y docentes que supervisan el aprendizaje.

## 2. Requisitos y alcance

### Requisitos funcionales

- RF-01: Recibir y validar consultas matemáticas.
- RF-02: Entregar respuestas con fuentes pertinentes.
- RF-03: Permitir consultas desde una interfaz web.
- RF-04: Personalizar contenidos según el nivel escolar.
- RF-05: Administrar usuarios e historiales individuales.
- RF-06: Registrar calificaciones oficiales.

### Requisitos no funcionales

- RNF-01: Validar las entradas y controlar errores.
- RNF-02: Proporcionar trazabilidad reproducible.
- RNF-03: Responder en menos de 1000 ms en modo simulado local.
- RNF-04: Ejecutar los servicios en contenedores sin exponer secretos.

### Alcance

- Imprescindible: RF-01, RF-02, RF-03.
- Deseable: RF-04.
- Fuera de alcance: RF-05, RF-06.

No se utilizarán datos personales de estudiantes.
El corpus es demostrativo y no constituye una
cobertura curricular completa.

## 3. Arquitectura

El usuario introduce una pregunta en la interfaz web.

FastAPI recibe la solicitud y Pydantic valida
la pregunta, el curso y la cantidad de fragmentos.

El adaptador de SIGRA permite utilizar un motor
simulado o reutilizar el RAG desarrollado en Gate 2,
que emplea ChromaDB y Gemini.

La API devuelve una respuesta JSON con fuentes,
modo de ejecución, latencia y trace_id.

Docker Compose coordina la API y la interfaz web.

Diagrama de referencia: diagrama_sigram3.png.

## 4. Criterios de aceptación

- CA-01 (RF-01): Al enviar "¿Cómo obtengo una fracción equivalente?" con curso 5 y k 3 a POST /consultas_v2, devuelve HTTP 200.
- CA-02 (RF-01): Al enviar curso "quinto", curso 9, curso 0, k 6 o una pregunta vacía, la API devuelve HTTP 422 en cada caso.
- CA-03 (RF-02): En modo simulado, al consultar por fracciones equivalentes, la respuesta contiene "2/3" y "4/6", y fuentes incluye "fracciones.md".
- CA-04 (RF-02): En modo simulado, al preguntar "¿Cuál es la capital de Japón?", responde "No tengo información suficiente en el contexto disponible." y devuelve fuentes vacías.
- CA-05 (RF-03): Al enviar una consulta válida de fracciones mediante POST /preguntar en la interfaz web, devuelve HTTP 200 y la fuente "fracciones.md".
- CA-06 (RNF-01): Una consulta con curso 9 devuelve HTTP 422 y una prueba automatizada confirma 0 llamadas al motor.
- CA-07 (RNF-02): Al ejecutar 2 consultas validas de fracciones, se obtienen 2 trace_id distintos y cada registro contiene fuentes, latencia_ms, modo y configuracion utilizada.
- CA-08 (RNF-03): Dos consultas completas de fracciones por la interfaz local en modo simulado tardan menos de 1000 ms cada una.
- CA-09 (RNF-04): Docker Compose inicia 2 servicios con imágenes versionadas y la interfaz permite realizar una consulta HTTP 200.
- CA-10 (RNF-04): La revisión del contexto de construcción confirma que el archivo ".env" y las credenciales reales están excluidos.

## 5. Plan de construcción por hitos

Horas disponibles: 18 h
Margen de imprevistos: 4 h
- H1 (2 h): Servicio FastAPI con contratos y validaciones. Cubre: RF-01, RNF-01. Se comprueba con: CA-01, CA-02, CA-06.
- H2 (2 h): Adaptador del motor simulado y reutilización del RAG Gate 2. Cubre: RF-02. Se comprueba con: CA-03, CA-04.
- H3 (3 h): Interfaz web conectada a la API. Cubre: RF-03. Se comprueba con: CA-05.
- H4 (3 h): Empaquetado y comunicación mediante Docker Compose. Cubre: RNF-04. Se comprueba con: CA-09, CA-10.
- H5 (4 h): Pruebas, documentación y ensayo de la defensa. Cubre: RNF-02, RNF-03. Se comprueba con: CA-07, CA-08.
