"""Entrenamiento por consola (ver sección 7 del prompt maestro)."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.db import SessionLocal
from app.ml.train import entrenar


def main() -> None:
    db = SessionLocal()
    try:
        modelo = entrenar(db, datos_origen="SINTETICO")
        print(f"Modelo {modelo.version} entrenado. Validación: {modelo.metricas_validacion}")
        print(f"Reservado: {modelo.metricas_reservado}")
    finally:
        db.close()


if __name__ == "__main__":
    main()
