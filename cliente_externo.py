"""Cliente HTTP externo de SIGRA - CORE 36."""

import argparse
import sys
import httpx2

from casos import CASOS, ejecutar_caso


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--url",
        default="http://127.0.0.1:8002"
    )
    args = parser.parse_args()

    aprobados = 0
    fallidos = 0

    print("CLIENTE EXTERNO - SIGRA")
    print(f"Servidor: {args.url}")
    print("-" * 60)

    with httpx2.Client(
        base_url=args.url,
        timeout=10.0
    ) as cliente:

        for caso in CASOS:
            ok, estado, cuerpo = ejecutar_caso(cliente, caso)

            resultado = "OK" if ok else "FALLO"

            print(
                f"{caso['id']}: {resultado} | "
                f"esperado={caso['estado']} real={estado}"
            )

            if ok:
                aprobados += 1
            else:
                fallidos += 1
                print(f"  Respuesta: {cuerpo[:150]}")

    print("-" * 60)
    print(f"Total: {len(CASOS)}")
    print(f"Aprobados: {aprobados}")
    print(f"Fallidos: {fallidos}")

    return 0 if fallidos == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
