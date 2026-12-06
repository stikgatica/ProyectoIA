# Bitácora de ajustes - SIGRA

Fecha: 2026-12-06.
Commit base: 88e4895.

## Ajuste 01 - Formato de respuesta

### Situación inicial

SIGRA ejecutaba el flujo completo mediante Docker
Compose, utilizando el motor simulado y el formato
directo.

### Hipótesis

Cambiar SIGRA_FORMATO de directo a pista debe
modificar la presentación de la respuesta sin
alterar el contenido matemático ni sus fuentes.

### Cambio realizado

Variable: SIGRA_FORMATO.

- Valor anterior: directo.
- Valor experimental: pista.

Se utilizó un archivo temporal de Docker Compose.

### Variables mantenidas

- SIGRA_MODO: simulado.
- Pregunta.
- Curso: 5.
- k: 3.
- Corpus de recuperación.
- Imágenes Docker.
- Código de la aplicación.

### Resultados observados

| Indicador | Directo | Pista |
|---|---|---|
| Fuente matemática | fracciones.md | fracciones.md |
| Prefijo Pista | No | Sí |
| Contenido matemático | Conservado | Conservado |
| Fuentes sin cobertura | 0 | 0 |
| Latencia matemática (ms) | 0.149 | 0.315 |
| Latencia sin cobertura (ms) | 0.101 | 0.058 |

Comparación automatizada: 6 de 6 comprobaciones.

### Decisión

Se conservan ambos formatos como opciones de
configuración, manteniendo directo como valor
predeterminado.

El formato pista demuestra un cambio controlado
de presentación, no una mejora pedagógica probada.

### Restauración

Se eliminó el archivo temporal de Compose y se
restauró SIGRA_FORMATO a directo.

Ambos servicios quedaron saludables.

### Evidencias

- sigra_m3/evidencias/bloque40_directo.json
- sigra_m3/evidencias/bloque40_pista.json
- sigra_m3/evidencias/bloque40_borde_directo.json
- sigra_m3/evidencias/bloque40_borde_pista.json
- sigra_m3/evidencias/bloque40_comparacion.txt
