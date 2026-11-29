"""Bloque 29. Preparo y valido ejemplos; este archivo no inicia entrenamiento."""
import json
from collections import Counter
from google.genai import types

# Clasifico mensajes, no estudiantes. Reutilizo las categorías de src/enrutamiento.py.
# Estos doce casos son ficticios y sirven para practicar el formato del dataset.
ejemplos_raw = [
    ("No entiendo cómo sumar fracciones con distinto denominador.", {"categoria": "dificultad"}),
    ("Al dividir 48 entre 6 me confundí con el procedimiento.", {"categoria": "dificultad"}),
    ("No sé ubicar el punto (2, 3) en el plano.", {"categoria": "dificultad"}),
    ("Intenté calcular el promedio, pero no sé entre cuánto dividir.", {"categoria": "dificultad"}),
    ("Hoy logré representar un medio con un dibujo.", {"categoria": "progreso"}),
    ("Ya resolví la multiplicación y comprobé el resultado.", {"categoria": "progreso"}),
    ("Ahora puedo identificar los números primos del ejercicio.", {"categoria": "progreso"}),
    ("Terminé la ecuación y confirmé mi respuesta reemplazando x.", {"categoria": "progreso"}),
    ("¿Qué significa denominador?", {"categoria": "consulta"}),
    ("¿Cómo se define un triángulo equilátero?", {"categoria": "consulta"}),
    ("¿Qué diferencia hay entre área y perímetro?", {"categoria": "consulta"}),
    ("¿Qué representa la mediana de un conjunto de datos?", {"categoria": "consulta"}),
]


def construir_ejemplos(datos):
    """Convierto cada pareja en el tipo de ejemplo que muestra el curso."""
    return [types.TuningExample(text_input=texto, output=json.dumps(salida, ensure_ascii=False))
            for texto, salida in datos]


def chequear_balance(datos: list[tuple[str, dict]]) -> Counter:
    """Cuento los ejemplos de cada categoría antes de considerar un entrenamiento."""
    return Counter(salida["categoria"] for _, salida in datos)


def validar_dataset(examples: list[types.TuningExample], claves_esperadas=("categoria",)) -> list[str]:
    """Reviso cantidad, duplicados y el formato exacto que quiero obtener."""
    problemas = []
    vistos = set()
    if len(examples) < 10:
        problemas.append("Necesito al menos 10 ejemplos.")
    for i, ejemplo in enumerate(examples):
        texto = ejemplo.text_input or ""
        if not texto.strip():
            problemas.append(f"ejemplo {i}: text_input vacío")
        if texto in vistos:
            problemas.append(f"ejemplo {i}: text_input duplicado")
        vistos.add(texto)
        if not ejemplo.output or not ejemplo.output.strip():
            problemas.append(f"ejemplo {i}: output vacío")
            continue
        try:
            salida = json.loads(ejemplo.output)
        except json.JSONDecodeError:
            problemas.append(f"ejemplo {i}: output no es JSON válido")
            continue
        if not isinstance(salida, dict):
            problemas.append(f"ejemplo {i}: output debe ser un objeto JSON")
            continue
        if set(salida) != set(claves_esperadas):
            problemas.append(f"ejemplo {i}: claves distintas de las esperadas")
        if salida.get("categoria") not in {"dificultad", "progreso", "consulta"}:
            problemas.append(f"ejemplo {i}: categoría no admitida")
    return problemas


if __name__ == "__main__":
    ejemplos = construir_ejemplos(ejemplos_raw)
    print("Balance:", dict(chequear_balance(ejemplos_raw)))
    problemas = validar_dataset(ejemplos)
    print(f"{len(ejemplos)} ejemplos, {len(problemas)} problemas encontrados")
    for problema in problemas:
        print(problema)
    if problemas:
        raise SystemExit(1)
    # Corrompo una copia para comprobar que el validador detecta un error real.
    rotos = construir_ejemplos(ejemplos_raw)
    rotos[0].output = json.dumps({"otra_clave": "dificultad"})
    detectados = validar_dataset(rotos)
    assert detectados
    print("Prueba negativa detectada:", detectados)
    print("No envié ningún trabajo de tuning. La preparación del dataset quedó validada.")
