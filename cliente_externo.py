import sys
import httpx2

BASE_URL = "http://127.0.0.1:8000"


def main() -> int:
    try:
        with httpx2.Client(base_url=BASE_URL, timeout=45.0) as cliente:
            salud = cliente.get("/salud")
            print(f"[GET /salud] HTTP {salud.status_code} -> {salud.json()}")

            valida = cliente.post(
                "/consultas",
                json={"pregunta": "¿Cuántas veces reintenta el cliente ante un TimeoutError?"},
            )
            print(f"[POST /consultas válida] HTTP {valida.status_code} -> {valida.json()}")

            sin_ctx = cliente.post(
                "/consultas",
                json={"pregunta": "¿Cuál es la capital de Francia?"},
            )
            print(f"[POST /consultas sin contexto] HTTP {sin_ctx.status_code} -> {sin_ctx.json()}")

            prot = cliente.get("/protocolos/PROT-1001")
            print(f"[GET /protocolos/PROT-1001] HTTP {prot.status_code} -> {prot.json()}")

            invalida = cliente.post("/consultas", json={"pregunta": "ab"})
            print(f"[POST /consultas inválida] HTTP {invalida.status_code} -> {invalida.json()}")
    except httpx2.ConnectError:
        print(
            f"No se pudo conectar a {BASE_URL}. "
            "Enciende el servidor en otra terminal con: uvicorn servicio.main:app --reload"
        )
        return 1
    except httpx2.TimeoutException:
        print(f"La petición a {BASE_URL} excedió el tiempo de espera.")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())