# Bloque 37 - Primera imagen contenerizada de SIGRA

Fecha: 2026-12-06.

## 1. Objetivo

Empaquetar la API de SIGRA en una imagen Docker
reproducible, ejecutada con un usuario sin privilegios
y sin incorporar credenciales al contenedor.

## 2. Configuracion tecnica

- Motor Docker: 29.10.1.
- Imagen: sigra-m3-api:0.1.0.
- Imagen base: python:3.14.8-slim.
- FastAPI: 0.165.0.
- Uvicorn: 0.55.0.
- Pydantic: 2.14.4.
- Starlette: 1.10.0.
- Usuario: app.
- UID: 10001.
- Directorio de trabajo: /app.
- Puerto interno: 8000.
- Puerto local de verificacion: 8099.
- Modo: simulado.
- Formato: directo.
- HEALTHCHECK: GET /salud.

## 3. Archivos incorporados

- Dockerfile.
- .dockerignore.
- requirements.txt.
- requirements-dev.txt.
- requirements-gate2.txt.
- verificar_dockerfile.py.
- verificar_imagen.py.

Las dependencias anteriores se conservaron en
requirements-gate2.txt.

## 4. Construccion y ejecucion

Construir:

    docker build -t sigra-m3-api:0.1.0 .

Ejecutar:

    docker run -d --rm --name sigra-m3-prueba -p 127.0.0.1:8099:8000 sigra-m3-api:0.1.0

Consultar:

    curl -fsS http://127.0.0.1:8099/salud

Swagger:

    http://127.0.0.1:8099/docs

Detener:

    docker stop sigra-m3-prueba

## 5. Verificacion estatica

| Regla | Resultado |
|---|---|
| DF-1: imagen base fija | PASA |
| DF-2: dependencias antes del codigo | PASA |
| DF-3: escucha en 0.0.0.0 | PASA |
| DF-4: usuario sin privilegios | PASA |
| DF-5: sin nombres sensibles en ENV o ARG | PASA |
| DF-6: exclusiones sensibles | PASA |
| DF-7: HEALTHCHECK | PASA |

Resultado: 7 de 7.
Codigo de salida: 0.

## 6. Verificacion dinamica

| Regla | Resultado |
|---|---|
| IMG-1: imagen existente | PASA |
| IMG-2: endpoint salud | PASA |
| IMG-3: UID distinto de cero | PASA |
| IMG-4: archivos sensibles no encontrados | PASA |
| IMG-5: matriz HTTP | PASA 19/19 |
| IMG-6: estado healthy | PASA |

Resultado: 6 de 6.
Codigo de salida: 0.

El verificador elimina el contenedor temporal
al finalizar.

## 7. Comparacion de entornos

| Entorno | Casos HTTP | Resultado |
|---|---|---|
| Windows nativo | 19/19 | PASA |
| Docker Linux | 19/19 | PASA |

Los escenarios HTTP conservan su comportamiento
en ambos entornos.

## 8. Falla controlada

Se creo un Dockerfile alternativo eliminando
exclusivamente la instruccion USER app.

La imagen defectuosa se construyo con una etiqueta
diferente, sin modificar la imagen original.

| Etapa | Dockerfile | Imagen | UID |
|---|---|---|---|
| Original | 7/7 | 6/6 | 10001 |
| Defectuosa | 6/7 | 5/6 | 0 |
| Original revalidada | 7/7 | 6/6 | 10001 |

DF-4 detecto la ausencia de USER.
IMG-3 detecto la ejecucion como root.

Ambos verificadores devolvieron codigo 1 ante
la falla y codigo 0 en la revalidacion original.

## 9. Seguridad

Se comprobo la ausencia de los siguientes archivos
y directorios en el contexto de aplicacion inspeccionado:

- .env
- credenciales.json
- .git
- .venv

Se utiliza una lista restrictiva de archivos permitidos
en .dockerignore.

El contenedor no requiere credenciales reales
ni acceso a Gemini en modo simulado.

Estas comprobaciones no constituyen una auditoria
exhaustiva de secretos o vulnerabilidades.

## 10. Evidencias

- evidencias/bloque37_verificar_dockerfile.txt
- evidencias/bloque37_dockerfile_falla.txt
- evidencias/bloque37_docker_build.txt
- evidencias/bloque37_cliente_docker.txt
- evidencias/bloque37_contenedor_manual.txt
- evidencias/bloque37_verificar_imagen.txt
- evidencias/bloque37_build_falla.txt
- evidencias/bloque37_imagen_falla.txt
- evidencias/bloque37_dockerfile_final.txt
- evidencias/bloque37_imagen_final.txt

## 11. Limitaciones y pendientes

La imagen funciona exclusivamente con el alcance
simulado de SIGRA.

No se ha certificado la instalacion limpia de Gate 2
a partir del archivo de dependencias respaldado.

La reproduccion en el equipo de un companero
permanece pendiente de ejecucion.

## 12. Conclusion

SIGRA dispone de una imagen Docker funcional,
con un usuario sin privilegios, comprobacion de salud
y validaciones estaticas y dinamicas automatizadas.

El ciclo verde-rojo-verde demuestra que los
verificadores detectan un defecto real de seguridad.

## 13. Regresion integral

Fecha: 2026-12-06.

- Pruebas aprobadas: 113 de 113.
- Pruebas fallidas: 0.
- Tiempo de ejecucion: 2.57 segundos.
- Advertencias de deprecacion: 18.
- Codigo de salida: 0.
- pip check: No broken requirements found.

Evidencia: evidencias/bloque37_regresion_integral.txt.

Las funcionalidades cubiertas por las pruebas
del Gate 2 y del modulo 3 mantienen su comportamiento.

Esta comprobacion se realizo utilizando el entorno
virtual existente y no certifica una instalacion
limpia de todas las dependencias del Gate 2.
