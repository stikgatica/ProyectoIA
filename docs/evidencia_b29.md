# Bloque 29 — Dataset de clasificación para SIGRA

Preparé 12 mensajes ficticios para clasificar la intención del mensaje,
sin clasificar al estudiante. Usé tres categorías: dificultad, progreso
y consulta, con cuatro ejemplos en cada una.

Ejecuté `python -m src.dataset_tuning_sigra`. El balance fue 4/4/4
y el validador encontró 0 problemas en los 12 ejemplos originales.

Después alteré una copia de un ejemplo. El validador detectó claves
distintas de las esperadas y una categoría no admitida. También ejecuté
las pruebas automáticas: 8 pasaron.

No envié un trabajo de tuning ni obtuve un modelo entrenado.