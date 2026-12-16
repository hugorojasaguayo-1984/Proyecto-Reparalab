# Registro de Pruebas de API (U3.2)

- **Fecha de ejecución:** 2026-12-16 03:55
- **Servidor probado:** `http://127.0.0.1:8000`
- **Total de casos:** 15

| ID | Método | Ruta | Esperado | Resultado | Detalle |
| --- | --- | --- | --- | --- | --- |
| V-01 | GET | `/salud` | 200 | **PASA** | HTTP 200 OK |
| V-02 | POST | `/consultas` | 200 | **PASA** | HTTP 200 OK |
| V-03 | POST | `/consultas` | 200 | **PASA** | HTTP 200 OK |
| V-04 | POST | `/consultas` | 200 | **PASA** | HTTP 200 OK |
| V-05 | GET | `/protocolos/PROT-1001` | 200 | **PASA** | HTTP 200 OK |
| I-01 | POST | `/consultas` | 422 | **PASA** | HTTP 422 OK |
| I-02 | POST | `/consultas` | 422 | **PASA** | HTTP 422 OK |
| I-03 | POST | `/consultas` | 422 | **PASA** | HTTP 422 OK |
| I-04 | POST | `/consultas` | 422 | **PASA** | HTTP 422 OK |
| I-05 | POST | `/consultas` | 422 | **PASA** | HTTP 422 OK |
| I-06 | POST | `/consultas` | 422 | **PASA** | HTTP 422 OK |
| I-07 | GET | `/protocolos/MAL-1` | 422 | **PASA** | HTTP 422 OK |
| I-08 | GET | `/protocolos/PROT-9999` | 404 | **PASA** | HTTP 404 OK |
| I-09 | GET | `/consultas` | 405 | **PASA** | HTTP 405 OK |
| I-10 | GET | `/ruta-inexistente` | 404 | **PASA** | HTTP 404 OK |
