# CORE 36 - Validacion HTTP y casos externos

Proyecto: SIGRA
Autor: Stik Gatica
Fecha de ejecucion: 06/12/2026

## 1. Objetivo

Validar el contrato HTTP de SIGRA mediante pruebas
automatizadas internas y solicitudes HTTP externas,
comprobando respuestas correctas, entradas invalidas
y deteccion de fallas controladas.

## 2. Entorno de pruebas

- Python 3.14.8.
- pytest 9.2.0.
- httpx 0.28.1.
- FastAPI y Uvicorn.
- URL: http://127.0.0.1:8001.
- Modo: simulado.
- Formato: directo.
- Sin consumo de servicios externos de IA.

## 3. Matriz de resultados HTTP

| Caso | Esperado | Real | Resultado |
|---|---|---|---|
| V01 | 200 | 200 | OK |
| V02 | 200 | 200 | OK |
| V03 | 200 | 200 | OK |
| V04 | 200 | 200 | OK |
| I01 | 422 | 422 | OK |
| I02 | 422 | 422 | OK |
| I03 | 422 | 422 | OK |
| I04 | 422 | 422 | OK |
| I05 | 405 | 405 | OK |
| I06 | 404 | 404 | OK |
| I07 | 422 | 422 | OK |
| B01 | 200 | 200 | OK |

La definicion de cada entrada, metodo y ruta
se encuentra en escenarios.py.

## 4. Pruebas internas

Se ejecutaron 17 pruebas mediante pytest.

Resultado: 17 aprobadas.
Tiempo total: 0.32 segundos.
Codigo de salida: 0.

Se observaron 17 avisos de deprecacion de LangSmith.
No se registraron fallos de las pruebas.

## 5. Pruebas externas

Se realizaron 12 solicitudes HTTP reales mediante
el cliente externo y el servidor Uvicorn.

Resultado: 12 de 12 exitosas.
Codigo de salida: 0.

La primera solicitud registro 452.743 ms.
Las 12 solicitudes estuvieron bajo 1000 ms.

Esta medicion corresponde al cliente HTTP de la API,
no al recorrido mediante la futura interfaz web.

## 6. Falla controlada

Se modifico temporalmente la expectativa del caso V01
desde HTTP 200 a HTTP 201, mediante el argumento
--falla-controlada.

Estado esperado: 201.
Estado real: 200.
Resultado: FALLO.

Resultado global: 11 de 12 pruebas exitosas.
Codigo de salida: 1.

El cliente detecto correctamente la discrepancia
sin modificar el servidor.

## 7. Recuperacion

Se ejecuto nuevamente la matriz original.

Resultado: 12 de 12 pruebas exitosas.
Codigo de salida: 0.

No se observaron cambios sin confirmar en api.py
ni motor.py mediante git diff.

## 8. Evidencias

- evidencias/bloque36_pytest.txt
- evidencias/bloque36_http.txt
- evidencias/http_local.json
- evidencias/bloque36_falla_controlada.txt
- evidencias/http_falla_local.json
- evidencias/bloque36_recuperacion.txt
- evidencias/http_recuperacion.json

## 9. Conclusion

SIGRA cumple los casos HTTP definidos para este
laboratorio en modo simulado.

La validacion interna y externa demuestra que
el servicio procesa entradas validas, rechaza
entradas invalidas y controla errores HTTP.

El ciclo verde-rojo-verde confirma que el cliente
detecta discrepancias en el contrato esperado.

La falla inducida corresponde a una expectativa
incorrecta del cliente, no a un defecto introducido
en el codigo del servidor.

Queda fuera de esta validacion la integracion real
con Gemini y el recorrido completo por la interfaz web.

## 10. Adecuacion a la consigna oficial de Skillnest

Se incorporaron los siguientes archivos:

- servicio/__init__.py
- servicio/main.py
- casos.py
- tests/test_api.py
- cliente_externo.py
- registrar_pruebas.py
- docs/registro_pruebas.md

Se documento el contrato de errores HTTP en OpenAPI:
200, 404, 405, 422, 500 y 503.

## 11. Resultados definitivos

| Comprobacion | Resultado |
|---|---|
| Casos validos | 6 |
| Casos invalidos | 13 |
| Pruebas internas finales | 38/38 |
| Pruebas externas httpx2 | 19/19 |
| Error 500 sin detalles internos | PASA |
| CA-06: cero llamadas al motor | PASA |
| Registro automatico Markdown | 19/19 |
| Deteccion de cobertura insuficiente | PASA |

Tiempo de ejecucion de pytest: 0.45 segundos.
Codigo de salida: 0.

## 12. Falla controlada del servidor

Se utilizo una copia aislada del proyecto.

Se modifico el limite superior del curso de 8 a 9
en el esquema Pydantic, sin modificar las expectativas
de las pruebas.

| Etapa | Pytest | Cliente externo |
|---|---|---|
| Original | 20/20 | 19/19 |
| Defecto inducido | 19/20 | 18/19 |
| Restauracion | 20/20 | 19/19 |

El caso I-06 detecto HTTP 200 cuando esperaba HTTP 422.

La validacion fue restaurada correctamente.
El repositorio original no recibio el defecto.

## 13. Verificacion de cobertura

Se creo una copia temporal con solo 3 casos invalidos
y sin casos HTTP 404 ni HTTP 405.

El registrador detecto los tres incumplimientos,
devolvio codigo de salida 1 e impidio generar
un registro de pruebas invalido.

## 14. Evidencias definitivas

- evidencias/bloque36_pytest_final.txt
- evidencias/bloque36_cliente_oficial.txt
- evidencias/bloque36_pytest_falla_real.txt
- evidencias/bloque36_cliente_falla_real.txt
- evidencias/bloque36_pytest_restaurado.txt
- evidencias/bloque36_cliente_restaurado.txt
- evidencias/bloque36_registro.txt
- evidencias/bloque36_cobertura_insuficiente.txt
- ../docs/registro_pruebas.md

## 15. Conclusion definitiva

Las pruebas demuestran que SIGRA cumple los contratos
HTTP definidos para el CORE 36 en modo simulado.

El ciclo verde-rojo-verde acredita la capacidad
de detectar defectos reales de validacion.

Se mantienen las pruebas anteriores de SIGRA
como cobertura complementaria.

La integracion real con Gemini y la interfaz web
no forman parte de esta validacion.

## 16. Auditoria final de regresion y seguridad

Fecha: 2026-12-06.

- Pruebas anteriores del Gate 2: 75.
- Pruebas incorporadas en el modulo 3: 38.
- Total de pruebas aprobadas: 113.
- Pruebas fallidas: 0.
- Tiempo de ejecucion: 3.72 segundos.
- Codigo de salida: 0.
- pip check: No broken requirements found.
- Archivo .env ignorado por Git.
- Archivo credenciales.json ignorado por Git.
- Ninguno de los dos archivos esta rastreado por Git.

Se observaron 18 advertencias de deprecacion
provenientes de LangSmith y ChromaDB, que no
impidieron aprobar las pruebas.

Evidencia: evidencias/bloque36_regresion_integral.txt.

La regresion integral confirma que las funcionalidades
cubiertas por las pruebas anteriores se mantienen operativas
despues de incorporar el CORE 36.
