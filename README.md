# Proyecto Gradual de Stik Gatica — Especialización en Desarrollo con IA Generativa (Accenture)

Este repositorio reúne los componentes que he desarrollado durante el curso. Comencé con un cliente de modelos de lenguaje en el Gate 1 y luego incorporé recuperación de documentos, evaluación, registros y supervisión para el Gate 2 de SIGRA.

Si desea ejecutar **Gate 2**, siga la sección «Cómo instalar y ejecutar SIGRA para Gate 2». La sección de Gate 1 conserva las instrucciones y registros de esa etapa.

## Cómo empezar: Gate 1

1. Abra el terminal Git Bash en Visual Studio Code y diríjase a la carpeta donde desea guardar el proyecto.
2. Clone este repositorio con `git clone https://github.com/stikgatica/ProyectoIA.git`.
3. Entre en la carpeta con `cd ProyectoIA`.
4. Abra el proyecto en Visual Studio Code con `code .`.
5. En el terminal del proyecto, cree el entorno virtual con `py -m venv .venv`.
6. Active el entorno con `source .venv/Scripts/activate`.
7. Para reproducir la etapa inicial del proyecto, instale sus dependencias con `python -m pip install -r requirements-gate2.txt`.
8. Si todavía no existe `.env`, créelo con `test -f .env || cp .env.example .env`.
9. Abra `.env` en Visual Studio Code, agregue su propia `GEMINI_API_KEY` y guarde el archivo. No suba la clave al repositorio.
10. Puede ejecutar los ejemplos de esta etapa con `python src/consumir_gemini.py` o `python src/consistencia.py`.

## Cómo instalar y ejecutar SIGRA para Gate 2

1. Abra el terminal `Git Bash` en Visual Studio Code y diríjase a la carpeta donde desea guardar el proyecto.
2. Clone el repositorio utilizando `git clone https://github.com/stikgatica/ProyectoIA.git`.
3. Entre en la carpeta del proyecto utilizando `cd ProyectoIA`.
4. Abra el proyecto en Visual Studio Code utilizando `code .`.
5. Cree el entorno virtual de Python utilizando `py -m venv .venv`.
6. Active el entorno virtual utilizando `source .venv/Scripts/activate`.
7. Instale las dependencias de esta etapa utilizando `python -m pip install -r requirements_practicas_sigra.txt`. Para Gate 2 utilice este archivo; `requirements-gate2.txt` conserva las dependencias anteriores del proyecto y contiene otra versión de `google-genai`.
8. Si todavía no existe el archivo `.env`, créelo utilizando `test -f .env || cp .env.example .env`. Abra el archivo en Visual Studio Code, agregue su clave `GEMINI_API_KEY` y guarde los cambios. No suba `.env` a GitHub.
9. Indexe los textos de práctica de SIGRA utilizando `python -m src.gate2_sigra indexar`.
10. Ejecute nuevamente `python -m src.gate2_sigra indexar` para comprobar que el índice se reutiliza sin agregar fragmentos duplicados.
11. Mida la precisión y la exhaustividad de la recuperación utilizando `python -m src.gate2_sigra evaluar --k 1`.
12. Realice una consulta completa utilizando `python -m src.gate2_sigra consultar --pregunta "¿Cómo obtengo una fracción equivalente?" --k 3`. Revise que la respuesta incluya citas y muestre sus fuentes, tokens, latencia y `trace_id`.
13. Ejecute las pruebas automatizadas utilizando `python -m pytest -q tests`.
14. Compruebe las versiones del prompt utilizando `python registro_prompts.py`, la pausa y reanudación de la supervisión humana utilizando `python grafo_supervision.py`, y los riesgos utilizando `python matriz_riesgos.py`.
15. Registre los resultados que obtuvo realmente en `docs/evidencia_gate2.md`. El corpus utilizado en esta demostración es material de práctica; no corresponde a documentos curriculares oficiales.

## Alcance y evidencias del Gate 2

- El corpus ubicado en `data/sigra/corpus_practica/` contiene textos didácticos de prueba. No es un conjunto completo de documentos curriculares oficiales.
- `src/gate2_sigra.py` integra la indexación incremental, la recuperación, el filtro de documentos sospechosos, la generación con fuentes y los registros de una consulta.
- `src/logging_rag_sigra.py` registra eventos y consumo sin escribir las preguntas ni las respuestas completas en el archivo de log del servicio Gate 2.
- `decision_personalizacion.md` explica por qué elijo RAG para esta etapa y compara esa opción con fine-tuning y PEFT.
- `registro_prompts.py`, `grafo_supervision.py` y `matriz_riesgos.py` documentan versiones, supervisión y riesgos.
- `docs/evidencia_gate2.md` contiene los resultados observados, incluida la instalación limpia realizada en otro equipo.

El archivo `gate2_sigra_local.jsonl` es un registro local de la ejecución y está excluido de Git. No incluya datos personales de estudiantes en las preguntas de demostración.

El costo mostrado por el programa es una **estimación**, no un cobro facturado. Para reproducir el cálculo de la consulta, `.env.example` incluye estas tarifas de referencia del nivel **Standard de pago**, en USD por millón de tokens, verificadas el 30 de noviembre de 2026 en la [tabla oficial de Google](https://ai.google.dev/gemini-api/docs/pricing): `SIGRA_EMBED_USD_M=0.15` para `gemini-embedding-001`, `SIGRA_INPUT_USD_M=0.25` y `SIGRA_OUTPUT_USD_M=1.50` para `gemini-3.1-flash-lite`. Al copiar `.env.example` a `.env`, revise que los modelos y precios sigan vigentes y reemplace únicamente el marcador de `GEMINI_API_KEY` por su clave local. Si usa el nivel gratuito, esta estimación con tarifas de pago **no es una factura ni el importe cobrado**. Si faltan tarifas o datos de consumo, el programa informa que el costo no está disponible.

## Estructura de carpetas

- `src/`: código fuente del proyecto y del servicio RAG.
- `data/sigra/corpus_practica/`: textos demostrativos utilizados para comprobar el RAG.
- `docs/`: documentación técnica y evidencias de ejecución.
- `tests/`: pruebas automatizadas.
- `requirements-gate2.txt`: respaldo de dependencias anteriores.
- `requirements.txt`: dependencias de ejecucion de la API simulada.
- `requirements-dev.txt`: dependencias de desarrollo y pruebas HTTP.
- `requirements_practicas_sigra.txt`: dependencias utilizadas para las prácticas de SIGRA y Gate 2.
- `.env.example`: plantilla de variables de entorno sin claves reales.
- `.gitignore`: archivos locales que no deben subirse, como `.env`, `.venv`, el índice generado y el log de Gate 2.

## Reglas que mantengo durante el proyecto

- No escribo contraseñas, claves API ni tokens en el código o en los archivos subidos a GitHub.
- Uso un entorno virtual para instalar las dependencias del proyecto.
- Distingo los textos demostrativos de las fuentes curriculares verificadas.
- Registro los resultados observados y señalo cuando una prueba fue simulada.

## Registro del ensayo de instalación limpia del Gate 1

- Fecha: 2026-10-24 18:30.
- Encontrado: faltaba `python-dotenv` en `requirements.txt`.
- Corregido: se agregó a las dependencias y se realizó el commit.
- Resultado tras esa corrección: `Error API KEY not valid`.

- Fecha: 2026-10-24 18:35.
- Encontrado: faltaba usar el nombre `GEMINI_API_KEY` en `.env.example`.
- Corregido: se ajustó el nombre de la variable.
- Resultado tras esa corrección: la ejecución funcionó.

## Registro del ensayo de rate limit del Gate 1

- Fecha: 2026-10-26.
- Peticiones enviadas: 10.
- Primera respuesta 429: petición número 4.
- Esperas observadas: 2.1 s y 4.2 s mediante backoff exponencial con jitter.
- Costo total registrado en ese ensayo: $0.00710.
- Resultado: las peticiones terminaron con éxito tras los reintentos.
## Modulo 3 - SIGRA en Docker

### Dependencias de desarrollo

    python -m pip install -r requirements-dev.txt

### Construccion de la imagen

    docker build -t sigra-m3-api:0.1.0 .

### Ejecucion del contenedor

    docker run -d --rm --name sigra-m3-prueba -p 127.0.0.1:8099:8000 sigra-m3-api:0.1.0

### Documentacion Swagger

http://127.0.0.1:8099/docs

### Detener el contenedor

    docker stop sigra-m3-prueba

### Verificacion automatizada

    python verificar_dockerfile.py
    python verificar_imagen.py

El verificador dinamico requiere que el puerto 8099
este disponible.

La imagen funciona en modo simulado y no requiere
credenciales de Gemini.

Para Gate 2 se mantiene requirements_practicas_sigra.txt.

Informe tecnico: sigra_m3/bloque37_docker.md

## CORE 38 - Docker Compose

## Requisitos

- Python 3.14.
- Docker Desktop con Docker Compose.
- Git.
- Puertos locales 8081 y 8099 disponibles.

Compruebe las herramientas:

    python --version
    docker compose version
    git --version

## Configuración

Desde la raíz del repositorio, en Git Bash:

    python -m venv .venv
    source .venv/Scripts/activate
    python -m pip install -r requirements-dev.txt
    python generar_secreto.py

Si ya existe un entorno virtual operativo, puede reutilizarlo.

El generador crea un secreto ficticio local.
No debe compartirse ni incorporarse a Git.

La configuración de Compose utiliza:

- SIGRA_MODO: simulado.
- SIGRA_FORMATO: directo.
- API_URL: http://api:8000, dirección interna.

Estas variables están declaradas en compose.yaml.

El archivo .env.example conserva las variables del Gate 2:

- GEMINI_API_KEY: credencial personal de Gemini.
- SIGRA_EMBED_USD_M: tarifa estimada de embeddings.
- SIGRA_INPUT_USD_M: tarifa estimada de entrada.
- SIGRA_OUTPUT_USD_M: tarifa estimada de salida.

El despliegue simulado no necesita una clave de Gemini
ni requiere crear un archivo .env.

## Cómo arrancar

Desde la raíz del repositorio:

    docker compose config --quiet
    docker compose up -d --build --wait

Direcciones disponibles:

- Interfaz: http://127.0.0.1:8081
- API: http://127.0.0.1:8099/docs
- Salud API: http://127.0.0.1:8099/salud

## Cómo comprobar que funciona

    docker compose ps

Los dos servicios deben aparecer como healthy.

Abra http://127.0.0.1:8081 y pregunte:

¿Cómo calculo el promedio?

Debe aparecer una respuesta matemática acompañada
de la fuente promedio.md y un identificador de traza.

Verificación de los Dockerfiles:

    python verificar_dockerfile.py
    python verificar_dockerfile.py interfaz/Dockerfile

Resultado esperado: 7/7 en cada uno.

Verificación de la composición activa:

    python verificar_compose.py
    python verificar_compose_dinamico.py

Resultado esperado: 6/6 en cada uno.

Verificación de secretos:

    python buscar_secretos.py sigra-m3-api:0.1.0
    python buscar_secretos.py sigra-m3-interfaz:0.1.0

Resultado esperado: 5/5 en cada imagen.

Verificación integral del despliegue:

    python verificar_stack.py

Resultado esperado: 7/7.
Este verificador arranca SIGRA, comprueba sus servicios
y detiene la composición al finalizar.

Verificación de la entrega:

    python verificar_entrega.py

Resultado esperado: 7/7 una vez realizada y
documentada la revisión cruzada.

## Cómo detener

    docker compose down

Compruebe que no quedan contenedores de SIGRA:

    docker compose ps -a

Estos comandos afectan únicamente al proyecto
Compose de SIGRA.

## Problemas frecuentes

- Puerto ocupado: comprobar con docker ps qué
  contenedor utiliza el puerto 8081 o 8099.
- Secreto local ausente: ejecutar generar_secreto.py
  antes de levantar la composición.
- Servicio no saludable: ejecutar docker compose logs api
  o docker compose logs interfaz.
- Error HTTP 503 en la interfaz: comprobar que
  la API esté disponible.
- Error HTTP 422: revisar los datos enviados.
  El curso debe estar entre 1 y 8.
- La respuesta indica información insuficiente:
  la pregunta puede estar fuera del corpus simulado.

## Verificación cruzada

Registro oficial: docs/verificacion_cruzada.md.

Informe técnico: sigra_m3/bloque38_compose.md.

La validación local anterior se conserva en
REVISION_CRUZADA.md como evidencia histórica.

## Bloque 39 - Pruebas parciales

Ejecutar pruebas parciales existentes:

    python -m pytest -v sigra_m3/test_sigra.py -k 'recuperacion or generacion or no_motor or fallo_motor or verificador'

Ejecutar pruebas aisladas de generacion y proxy:

    python -m pytest -v tests/test_pruebas_parciales.py

Ejecutar regresion integral:

    python -m pytest -q tests sigra_m3/test_sigra.py

Resultados verificados al 2026-12-06:

- Pruebas parciales existentes: 5/5.
- Nuevas pruebas aisladas: 6/6.
- Defecto controlado detectado y corregido.
- Regresion integral: 119/119.

Informe: sigra_m3/bloque39_pruebas_parciales.md

## Bloque 40 - Ejecucion completa

Se verifico el flujo integrado de SIGRA mediante
Docker Compose utilizando datos sinteticos.

Configuraciones evaluadas:

- SIGRA_FORMATO=directo.
- SIGRA_FORMATO=pista.

Se mantuvieron las mismas entradas y el modo simulado.

Resultados:

- Cuatro consultas ejecutadas correctamente.
- Comparacion automatizada: 6/6.
- Fuentes matematicas conservadas.
- Caso sin cobertura controlado.
- Configuracion original restaurada.

Informe: sigra_m3/bloque40_ejecucion_completa.md

## CORE 41 - Registro de ejecucion completa

Verificar la aplicacion:

    python verificar_ejecucion.py

Generar el registro sobre codigo confirmado:

    python registrar_ejecucion.py

Verificar el registro:

    python verificar_registro.py

Archivos principales:

- escenarios.py
- docs/bitacora_ajustes.md
- docs/registro_ejecucion.md
- docs/registro_ejecucion_datos.json

La ejecucion utiliza el motor simulado
deliberadamente, sin respaldo automatico.
