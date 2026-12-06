"""Presupuesto de alcance del MVP de SIGRA."""

HORAS_DISPONIBLES = 18
MARGEN_IMPREVISTOS = 4
RESERVA_PRUEBAS = 4

FUNCIONALIDADES = [
    ("RF-01", "API FastAPI y validaciones", 2),
    ("RF-02", "Integracion del motor RAG", 2),
    ("RF-03", "Interfaz web", 3),
    ("RNF-04", "Docker y Compose", 3),
]

presupuesto = (
    HORAS_DISPONIBLES
    - MARGEN_IMPREVISTOS
    - RESERVA_PRUEBAS
)

estimacion = sum(f[2] for f in FUNCIONALIDADES)

print("PRESUPUESTO DE ALCANCE - SIGRA")
print("-" * 45)
print(f"Horas disponibles: {HORAS_DISPONIBLES} h")
print(f"Margen de imprevistos: {MARGEN_IMPREVISTOS} h")
print(f"Reserva de pruebas y defensa: {RESERVA_PRUEBAS} h")
print(f"Presupuesto: {presupuesto} h")

print("\nFUNCIONALIDADES")

for codigo, nombre, horas in FUNCIONALIDADES:
    print(f"{codigo}: {nombre} - {horas} h")

print(f"\nTotal de construccion: {estimacion} h")
print(f"Saldo disponible: {presupuesto - estimacion} h")

if estimacion <= presupuesto:
    print("RESULTADO: El alcance cabe en el presupuesto.")
else:
    raise SystemExit("ERROR: El alcance supera el presupuesto.")
