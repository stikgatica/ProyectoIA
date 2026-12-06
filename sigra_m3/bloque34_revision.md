# Bloque 34 - Criterios de aceptación y plan por hitos

## Proyecto
SIGRA - Sistema de reforzamiento matemático.

## Criterios de aceptación
Se definieron tres requisitos funcionales y cuatro
requisitos no funcionales, cada uno asociado a criterios
de aceptación y pruebas identificables.

## Plan de implementación
Se definieron cinco hitos con sus respectivas
dependencias y evidencias esperadas.

## Hallazgos de la revisión técnica

| Hallazgo | Decisión adoptada |
|---|---|
| El ejemplo de clases utiliza información comercial. | Adaptar el servicio a contenidos matemáticos. |
| Una respuesta simulada puede confundirse con una real. | Identificar el modo de ejecución en la respuesta. |
| El curso no determina todavía la dificultad del contenido. | Declarar la personalización por nivel fuera del alcance actual. |
| El proveedor externo puede aumentar la latencia. | Aplicar el criterio de 1000 ms exclusivamente al modo simulado. |

## Resultados observados
- 17 comprobaciones estructurales aprobadas.
- 7 casos negativos planificados.
- 5 hitos definidos.
- Falla controlada detectada correctamente.
- Código de salida de la falla: 1.
- Ficha original verificada después de la prueba.

## Falla controlada
Se eliminó el criterio de aceptación RF01 en una
copia temporal de la ficha.

El verificador detectó la inconsistencia y terminó
con código de salida 1.

La ficha original no fue modificada.

## Evidencias
- ficha.json
- verificar_ficha.py
- evidencias/bloque34_ficha.txt
- evidencias/bloque34_falla_controlada.txt

## Limitaciones
El verificador es de elaboración propia.
La revisión cruzada humana permanece pendiente.
Los criterios de aceptación serán comprobados
durante la implementación de los siguientes bloques.
