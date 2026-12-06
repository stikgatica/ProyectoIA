# Bloque 40 - Ejecucion completa con datos simulados

Fecha: 2026-12-06.
Proyecto: SIGRA.
Commit base: 88e4895.

## 1. Objetivo

Ejecutar el flujo completo de SIGRA con datos
sinteticos y evaluar el efecto de modificar
una unica variable de configuracion.

## 2. Entorno de ejecucion

- Docker Compose.
- API: puerto 8099.
- Interfaz: puerto 8081.
- Motor: simulado.
- Ambos servicios en estado healthy.
- Sin llamadas a proveedores externos.

## 3. Datos sinteticos

### E2E-01: Consulta matematica

Pregunta: Como obtengo una fraccion equivalente?
Curso: 5.
k: 3.

Resultado esperado: respuesta matematica
con referencia a fracciones.md.

### E2E-02: Caso sin cobertura

Pregunta: Cual es la capital de Marte?
Curso: 5.
k: 3.

Resultado esperado: informacion insuficiente
y ausencia de fuentes inventadas.

## 4. Configuraciones comparadas

| Parametro | Ejecucion A | Ejecucion B |
|---|---|---|
| SIGRA_MODO | simulado | simulado |
| SIGRA_FORMATO | directo | pista |
| Curso | 5 | 5 |
| k | 3 | 3 |
| Entradas | Identicas | Identicas |

Se modifico exclusivamente SIGRA_FORMATO
mediante un archivo temporal de Compose.

## 5. Resultados

| Indicador | Directo | Pista |
|---|---|---|
| Fuente matematica | fracciones.md | fracciones.md |
| Contenido matematico | Correcto | Correcto |
| Prefijo Pista | No | Si |
| Fuentes caso sin cobertura | 0 | 0 |
| Latencia matematica ms | 0.149 | 0.315 |
| Latencia caso de borde ms | 0.101 | 0.058 |

Las cuatro consultas generaron trazas diferentes.

## 6. Verificacion

- Cambio de formato: PASA.
- Conservacion del contenido: PASA.
- Conservacion de fuentes: PASA.
- Caso sin cobertura: PASA.
- Trazabilidad independiente: PASA.
- Latencias validas: PASA.

Resultado: 6/6.
Codigo de salida: 0.

## 7. Justificacion del ajuste

Se selecciono SIGRA_FORMATO para comprobar que
la configuracion de ejecucion modifica la salida
sin alterar la recuperacion de fuentes ni el
contenido matematico.

Mantener las entradas identicas permite atribuir
el cambio observado a la variable modificada.

## 8. Restauracion

Se restauro el formato directo y se elimino
el archivo temporal de Compose.

Ambos servicios recuperaron o mantuvieron
su estado healthy.

compose.yaml permanecio sin modificaciones.

## 9. Evidencias

Directorio: sigra_m3/evidencias/

- bloque40_entrada.json
- bloque40_entrada_borde.json
- bloque40_directo.json
- bloque40_pista.json
- bloque40_borde_directo.json
- bloque40_borde_pista.json
- bloque40_comparacion.txt

## 10. Limitaciones

El motor simulado modifica el formato mediante
un prefijo. No se evalua la calidad de un LLM
ni la efectividad pedagogica de las pistas.

Las latencias corresponden al motor y no
al recorrido HTTP completo.

Las mediciones individuales no constituyen
una prueba comparativa de rendimiento.

## 11. Conclusion

SIGRA ejecuto correctamente su flujo completo
con dos configuraciones y datos sinteticos.

El cambio de configuracion fue controlado,
verificable y reversible.
