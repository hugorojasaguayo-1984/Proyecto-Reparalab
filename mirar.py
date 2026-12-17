"""Lupa rápida para inspeccionar una sola petición HTTP contra la API."""

import json
import sys

from fastapi.testclient import TestClient

from servicio.main import app


def main() -> int:
    if len(sys.argv) < 3:
        print("Uso: python mirar.py <METODO> <RUTA> [JSON]")
        print('Ejemplo: python mirar.py GET /salud')
        return 1

    metodo = sys.argv[1].upper()
    ruta = sys.argv[2]
    cuerpo = None

    if len(sys.argv) >= 4:
        texto_json = sys.argv[3]
        try:
            cuerpo = json.loads(texto_json)
        except json.JSONDecodeError as error:
            print(f"JSON inválido: {error}")
            return 1

    cliente = TestClient(app)
    respuesta = cliente.request(metodo, ruta, json=cuerpo)

    print(f"Estado: {respuesta.status_code}")
    try:
        datos = respuesta.json()
        print(json.dumps(datos, ensure_ascii=False, indent=2))
    except ValueError:
        print(respuesta.text)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())