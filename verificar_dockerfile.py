from __future__ import annotations

import re
import sys
from pathlib import Path


def _unir_lineas(texto: str) -> list[str]:
    lineas_crudas = texto.splitlines()
    resultado: list[str] = []
    acumulada = ""
    for linea in lineas_crudas:
        limpia = linea.strip()
        if not limpia or limpia.startswith("#"):
            continue
        if limpia.endswith("\\"):
            acumulada += limpia[:-1].strip() + " "
        else:
            resultado.append((acumulada + limpia).strip())
            acumulada = ""
    if acumulada:
        resultado.append(acumulada.strip())
    return resultado


def verificar(ruta: Path) -> int:
    if not ruta.exists():
        print(f"No existe el archivo: {ruta}")
        return 1

    texto = ruta.read_text(encoding="utf-8")
    lineas = _unir_lineas(texto)

    from_line = next((l for l in lineas if l.upper().startswith("FROM ")), "")
    df1 = bool(from_line and ":" in from_line and ":latest" not in from_line.lower())

    patron_secreto = re.compile(r"(KEY|TOKEN|SECRET|PASSWORD)", re.IGNORECASE)
    df2 = not any(
        (l.upper().startswith("ENV ") or l.upper().startswith("ARG "))
        and patron_secreto.search(l)
        for l in lineas
    )

    idx_req = next((i for i, l in enumerate(lineas) if "COPY" in l.upper() and "requirements.txt" in l), -1)
    idx_pip = next((i for i, l in enumerate(lineas) if "PIP INSTALL" in l.upper() and "--no-cache-dir" in l.lower()), -1)
    idx_app = next(
        (i for i, l in enumerate(lineas) if l.upper().startswith("COPY ") and "requirements.txt" not in l),
        -1,
    )
    df3 = idx_req != -1 and idx_pip != -1 and idx_app != -1 and idx_req < idx_pip < idx_app

    df4 = not any(re.match(r"^COPY\s+\.\s+\.", l, re.IGNORECASE) for l in lineas)

    users = [l.split(None, 1)[1].strip() for l in lineas if l.upper().startswith("USER ") and len(l.split()) > 1]
    df5 = bool(users and users[-1].lower() not in {"root", "0"})

    tiene_expose = any(l.upper().startswith("EXPOSE ") for l in lineas)
    tiene_health = any(l.upper().startswith("HEALTHCHECK ") and "/salud" in l for l in lineas)
    df6 = tiene_expose and tiene_health

    df7 = any(
        l.upper().startswith("CMD ") and "uvicorn" in l and "--host" in l and "0.0.0.0" in l and "[" in l
        for l in lineas
    )

    comprobaciones = [
        ("DF-1", "Imagen base con versión fija (sin :latest)", df1),
        ("DF-2", "Sin secretos en ENV o ARG", df2),
        ("DF-3", "requirements.txt instalado con --no-cache-dir antes del código", df3),
        ("DF-4", "Copia selectiva (sin COPY . .)", df4),
        ("DF-5", "Usuario no administrador (USER no root)", df5),
        ("DF-6", "Puerto expuesto (EXPOSE) y HEALTHCHECK en /salud", df6),
        ("DF-7", "Arranque de uvicorn en formato lista escuchando en 0.0.0.0", df7),
    ]

    aprobadas = 0
    for codigo, desc, ok in comprobaciones:
        estado = "PASA " if ok else "FALLA"
        print(f"{estado} {codigo}: {desc}")
        if ok:
            aprobadas += 1

    print(f"\nResultado: {aprobadas} de {len(comprobaciones)} comprobaciones aprobadas.")
    return 0 if aprobadas == len(comprobaciones) else 1


if __name__ == "__main__":
    objetivo = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("Dockerfile")
    sys.exit(verificar(objetivo))