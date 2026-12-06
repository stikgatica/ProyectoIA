# Registro de pruebas de la API
Fecha: 2026-12-06
Servicio probado: http://127.0.0.1:8002 (cliente: httpx2)
Resultado: 19 de 19 casos cumplidos

| Caso | Descripción | Petición | Esperado | Obtenido | Resultado |
|---|---|---|---|---|---|
| V-01 | CA-01 y CA-03: fracciones equivalentes | POST /consultas_v2 {"pregunta": "¿Cómo obtengo una fracción... | 200 | 200 | PASA |
| V-02 | Consulta sobre perimetro | POST /consultas_v2 {"pregunta": "¿Cómo calculo el perímetro... | 200 | 200 | PASA |
| V-03 | Consulta sobre promedio | POST /consultas_v2 {"pregunta": "¿Cómo calculo el promedio?... | 200 | 200 | PASA |
| V-04 | CA-04: consulta sin cobertura | POST /consultas_v2 {"pregunta": "¿Cuál es la capital de Jap... | 200 | 200 | PASA |
| V-05 | Comprobacion de salud | GET /salud | 200 | 200 | PASA |
| V-06 | Curso y k en limite inferior | POST /consultas_v2 {"pregunta": "   promedio   ", "curso": ... | 200 | 200 | PASA |
| I-01 | Falta campo obligatorio pregunta | POST /consultas_v2 {"curso": 5} | 422 | 422 | PASA |
| I-02 | CA-02 y CA-06: pregunta vacia | POST /consultas_v2 {"pregunta": "", "curso": 5, "k": 3} | 422 | 422 | PASA |
| I-03 | Pregunta solo con espacios | POST /consultas_v2 {"pregunta": "   ", "curso": 5, "k": 3} | 422 | 422 | PASA |
| I-04 | Pregunta de 501 caracteres | POST /consultas_v2 {"pregunta": "aaaaaaaaaaaaaaaaaaaaaaaaaa... | 422 | 422 | PASA |
| I-05 | Pregunta de tipo numerico | POST /consultas_v2 {"pregunta": 123, "curso": 5, "k": 3} | 422 | 422 | PASA |
| I-06 | CA-02: curso superior a 8 | POST /consultas_v2 {"pregunta": "promedio", "curso": 9, "k"... | 422 | 422 | PASA |
| I-07 | CA-02: curso enviado como texto | POST /consultas_v2 {"pregunta": "promedio", "curso": "quint... | 422 | 422 | PASA |
| I-08 | CA-02: k superior a 5 | POST /consultas_v2 {"pregunta": "promedio", "curso": 5, "k"... | 422 | 422 | PASA |
| I-09 | Cuerpo JSON mal formado | POST /consultas_v2 {"pregunta": | 422 | 422 | PASA |
| I-10 | Metodo HTTP no permitido | GET /consultas_v2 | 405 | 405 | PASA |
| I-11 | Ruta inexistente | GET /no-existe | 404 | 404 | PASA |
| I-12 | CA-02: curso inferior a 1 | POST /consultas_v2 {"pregunta": "promedio", "curso": 0, "k"... | 422 | 422 | PASA |
| I-13 | k inferior a 1 | POST /consultas_v2 {"pregunta": "promedio", "curso": 5, "k"... | 422 | 422 | PASA |
