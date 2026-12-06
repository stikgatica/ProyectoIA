# CORE 38 - Docker Compose, secretos y verificacion cruzada

Fecha: 2026-12-06.

## 1. Objetivo

Orquestar los servicios de SIGRA mediante Docker Compose,
garantizando comunicacion interna, disponibilidad inicial,
manejo de errores y aislamiento de secretos.

## 2. Arquitectura

Navegador -> Interfaz -> API -> Motor SIGRA
Navegador <- Interfaz <- API <- Motor SIGRA

| Servicio | Imagen | Puerto local |
|---|---|---|
| API | sigra-m3-api:0.1.0 | 8099 |
| Interfaz | sigra-m3-interfaz:0.1.0 | 8081 |

Ambos servicios utilizan internamente el puerto 8000.

Red: sigra-m3_red_sigra.

La interfaz utiliza http://api:8000 para acceder a la API.

## 3. Configuracion

- Imagenes con etiquetas fijas.
- HEALTHCHECK en ambos servicios.
- Dependencia mediante service_healthy.
- Red bridge compartida.
- Puertos publicados exclusivamente en localhost.
- Usuario sin privilegios root.
- Modo simulado y formato directo.

## 4. Gestion de secretos

Se genera un secreto ficticio mediante generar_secreto.py.

Ubicacion local:

    .secrets/sigra_demo_token.txt

Ubicacion en el contenedor API:

    /run/secrets/sigra_demo_token

El archivo esta excluido de Git y del contexto Docker.

La interfaz no recibe el secreto.

El verificador compara la huella SHA-256 del archivo
local con la del secreto montado, sin revelar su valor.

## 5. Verificacion estatica

| Regla | Resultado |
|---|---|
| C-1: servicios api e interfaz | PASA |
| C-2: etiquetas fijas | PASA |
| C-3: salud y dependencia | PASA |
| C-4: red compartida | PASA |
| C-5: secreto exclusivo API | PASA |
| C-6: puertos locales y exclusion Git | PASA |

Resultado: 6/6.
Codigo de salida: 0.

## 6. Verificacion dinamica

| Regla | Resultado |
|---|---|
| D-1: servicios saludables | PASA |
| D-2: comunicacion interna | PASA |
| D-3: consulta integrada | PASA |
| D-4: contratos HTTP | PASA |
| D-5: usuarios y secretos | PASA |
| D-6: inspeccion de imagenes | PASA |

Resultado: 6/6.
Matriz HTTP: 19/19.
Curso invalido desde interfaz: HTTP 422.

## 7. Fallas controladas

### Falla estatica

Se modifico una copia de compose.yaml, reemplazando
service_healthy por service_started.

Resultado: C-3 detecto el incumplimiento.
Reglas aprobadas: 5/6.
Codigo de salida: 1.

### Falla dinamica

Se detuvo exclusivamente la API de SIGRA.

La interfaz mantuvo su endpoint de salud operativo
y devolvio HTTP 503 ante una consulta matematica.

Codigo de error: api_no_disponible.

El verificador dinamico detecto fallas D-1 a D-5.

Reglas aprobadas: 1/6.
Codigo de salida: 1.

## 8. Restauracion

Se inicio nuevamente la API y se elimino
la copia defectuosa de Compose.

| Etapa | Estatico | Dinamico |
|---|---|---|
| Original | 6/6 | 6/6 |
| Defectuosa | 5/6 | 1/6 |
| Restaurada | 6/6 | 6/6 |

Los dos servicios recuperaron su estado healthy.

## 9. Evidencias

Los registros de ejecucion se encuentran en:

    sigra_m3/evidencias/bloque38_*.txt

## 10. Reproduccion

El procedimiento se encuentra documentado en README.md.

La revision cruzada independiente permanece pendiente.

## 11. Limitaciones

- Motor simulado, sin conexion real a Gemini.
- El secreto ficticio demuestra montaje y aislamiento,
  no autenticacion funcional de las consultas.
- Las verificaciones de seguridad no constituyen
  una auditoria exhaustiva de vulnerabilidades.
- Las reglas C y D son adaptaciones propias de SIGRA.

## 12. Conclusion

SIGRA dispone de una aplicacion de dos servicios
coordinados mediante Docker Compose, con verificaciones
automatizadas y manejo controlado de indisponibilidad.

## 13. Regresion integral

Fecha: 2026-12-06.

- Pruebas aprobadas: 113 de 113.
- Pruebas fallidas: 0.
- Tiempo: 2.43 segundos.
- Advertencias de deprecacion: 18.
- Codigo de salida: 0.
- pip check: No broken requirements found.

Evidencia: evidencias/bloque38_regresion_integral.txt.

No se detectaron regresiones en las funcionalidades
cubiertas por la suite existente.

La instalacion limpia y la revision independiente
requieren comprobaciones adicionales.
