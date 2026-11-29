# Bloque 24 — Índice persistente de práctica SIGRA

Trabajé con cinco documentos de `data/sigra/corpus_practica`.
Al ejecutar `python -m src.rag_sigra_practica indexar`,
preparé 5 fragmentos y guardé 5 en Chroma.

En una ejecución nueva, `python -m src.rag_sigra_practica contar`
mostró nuevamente 5 fragmentos. Esto comprueba que pude reabrir
el índice sin volver a indexar los documentos.

La prueba automática del RAG terminó con 5 pruebas aprobadas.
Como comprobación adicional, consulté cómo obtener una fracción
equivalente; la respuesta utilizó `fracciones.md` y citó [1].
Los documentos de este corpus son material de práctica, no
documentos curriculares oficiales.

Elegí fragmentos de hasta 400 caracteres porque los documentos de esta práctica son breves y así puedo recuperar ideas completas. Configuré un solapamiento de 50 caracteres para conservar parte del contexto cuando un documento se divida en varios fragmentos. En esta ejecución, cada uno de los cinco documentos produjo un solo fragmento; por eso el solapamiento no llegó a utilizarse.