"""Preparacion del secreto ficticio local de SIGRA."""

import secrets
import re
from pathlib import Path

BASE = Path(__file__).resolve().parent

ruta = BASE / ".secrets" / "sigra_demo_token.txt"

ruta.parent.mkdir(parents=True, exist_ok=True)

try:
    with ruta.open("x", encoding="utf-8") as archivo:
        archivo.write(secrets.token_hex(32))

    print("OK: secreto de demostracion generado.")

except FileExistsError:
    print("OK: secreto existente conservado.")

valor = ruta.read_text(encoding="utf-8").strip()

if not re.fullmatch(r"[0-9a-f]{64}", valor):
    raise SystemExit("ERROR: formato del secreto incorrecto.")

print("OK: formato del secreto validado.")
print("El contenido del secreto no se muestra.")
