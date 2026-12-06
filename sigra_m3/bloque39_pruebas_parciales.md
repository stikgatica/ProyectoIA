# Bloque 39 - Pruebas parciales antes de integrar

Fecha: 2026-12-06.
Proyecto: SIGRA.
Commit base: dadfe70.

## 1. Objetivo

Verificar individualmente los componentes de SIGRA,
identificando incompatibilidades entre sus contratos
antes de realizar pruebas de integracion completa.

## 2. Contratos entre componentes

### CI-01: Navegador - Proxy

Ruta: POST /consultar.

Entrada:
- pregunta: string.
- curso: entero.
- k: entero.

Salida:
- JSON retornado por la API.
- Conservacion del estado HTTP.

### CI-02: Proxy - API

Ruta: POST /consultas_v2.
Formato: application/json.

Restricciones:
- pregunta: entre 3 y 500 caracteres.
- curso: entero entre 1 y 8.
- k: entero entre 1 y 5, por defecto 3.
- No se admiten campos adicionales.

Una entrada invalida genera HTTP 422.

### CI-03: API - Motor

Funcion:

    consultar(pregunta, k, modo, formato)

La API valida el curso, pero actualmente no lo
transfiere al motor.

Salida: diccionario compatible con Respuesta.

### CI-04: Recuperacion - Generacion

Funcion:

    recuperar_simulado(pregunta)

Salida:

    list[tuple[str, str]]

Cada tupla contiene el nombre de la fuente
y su contenido textual.

Si no existen coincidencias, retorna una lista vacia.

### CI-05: Generacion - Motor

Funcion:

    generar_simulado(documentos, formato)

Salida:

    tuple[str, list[str]]

El primer elemento contiene la respuesta.
El segundo contiene los nombres de las fuentes.

Formatos comprobados:
- directo.
- pista.

### CI-06: Motor - API

Campos del contrato Respuesta:

- respuesta: str.
- fuentes: list[str].
- trace_id: str.
- latencia_ms: float no negativo.
- modo: str.
- formato: str.
- uso: dict o null.

### CI-07: Manejo de errores

- 404: ruta no encontrada.
- 405: metodo no permitido.
- 422: entrada invalida.
- 500: error interno.
- 503: motor o API no disponible.

Los errores deben evitar revelar credenciales
o detalles internos del sistema.

## 3. Plan de pruebas parciales

| ID | Componente | Comprobacion | Estado |
|---|---|---|---|
| PP-01 | Recuperacion | Fuente pertinente | PASA |
| PP-02 | Recuperacion | Consulta sin cobertura | PASA |
| PP-03 | Generacion | Formato directo y pista | PASA |
| PP-04 | API | Entrada invalida sin invocar motor | PASA |
| PP-05 | API | Falla controlada del motor | PASA |
| PP-06 | Verificador | Deteccion de resultado incorrecto | PASA |
| PP-07 | Proxy | Reenvio correcto de solicitud | PASA |
| PP-08 | Proxy | Conservacion de HTTP 422 | PASA |
| PP-09 | Proxy | Manejo de API no disponible | PASA |
| PP-10 | Contrato | Deteccion de tipo incompatible | PASA |

## 4. Estrategia

Reutilizar las pruebas existentes.

Incorporar pruebas aisladas del proxy mediante
respuestas simuladas y monkeypatch.

No realizar llamadas a Gemini ni modificar
el indice persistente del Gate 2.

Introducir un desajuste de contrato controlado,
comprobar su deteccion y restaurar la condicion
correcta.

## 5. Resultados

- Pruebas parciales existentes: 5/5.
- Nuevas pruebas aisladas: 6/6.
- Regresion integral: 119/119.
- Pruebas fallidas en regresion: 0.
- Tiempo de regresion: 2.40 segundos.
- Advertencias de deprecacion: 18.
- Codigo de salida final: 0.

## 6. Evidencias

Directorio: sigra_m3/evidencias/

## 7. Limitaciones

El alcance de estas pruebas corresponde al modo
simulado de SIGRA.

Los contratos documentan la implementacion actual,
sin incorporar nuevas funcionalidades.

## 8. Desajuste controlado de contrato

### Defecto introducido

En una copia aislada del proyecto se modifico
interfaz/main.py para convertir el campo curso
de entero a cadena de texto.

Entrada esperada:

    {"curso": 5}

Entrada defectuosa:

    {"curso": "5"}

### Deteccion

Prueba responsable:

    test_proxy_reenvia_contrato

La prueba detecto un AssertionError al comparar
el JSON enviado por el proxy con el contrato esperado.

### Correccion

Se restauro la serializacion original:

    data=json.dumps(datos).encode("utf-8"),

No se modifico el codigo del proyecto original.

## 9. Ciclo verde-rojo-verde

| Etapa | Aprobadas | Fallidas | Codigo de salida |
|---|---|---|---|
| Copia original | 6 | 0 | 0 |
| Defecto controlado | 5 | 1 | 1 |
| Copia restaurada | 6 | 0 | 0 |
| Regresion integral | 119 | 0 | 0 |

## 10. Trazabilidad de evidencias

- bloque39_pruebas_base.txt
- bloque39_pruebas_aisladas.txt
- bloque39_copia_base.txt
- bloque39_falla_controlada.txt
- bloque39_restauracion.txt
- bloque39_regresion_integral.txt

Ubicacion: sigra_m3/evidencias/

## 11. Conclusion

Las pruebas parciales permiten localizar defectos
de contrato antes de integrar todos los componentes.

Se comprobo la recuperacion, generacion, validacion
de entradas, manejo de errores y transporte HTTP.

Las seis nuevas pruebas fueron incorporadas a
la suite de regresion, alcanzando 119 pruebas.

La actividad se realizo sin llamadas a Gemini
ni cambios en el motor original o Gate 2.
