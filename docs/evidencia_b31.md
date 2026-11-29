# Bloque 31 — Trazas, filtro y consumo en SIGRA

Ejecuté dos consultas simuladas. Cada una tuvo un trace_id diferente,
y los eventos de una misma consulta conservaron su identificador.

En ambas consultas recuperé un documento limpio y uno con una
instrucción simulada de inyección. El filtro descartó
`ataque_simulado.md` antes de enviar el contexto al modelo.
Quedó un documento limpio y una cita.

El mensaje simulado informó 210 tokens de entrada, 18 de salida
y 228 en total. Estos números comprueban el registro del consumo,
pero no son tokens facturados por una llamada real. Los eventos
no guardaron el texto completo de las preguntas ni de los documentos.

Las cuatro pruebas específicas del bloque pasaron. El filtro
reconoce los patrones ensayados; esto no demuestra que detecte
cualquier forma de inyección.