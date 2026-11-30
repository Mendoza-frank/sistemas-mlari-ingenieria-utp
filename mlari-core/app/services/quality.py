"""Calidad de adquisición: fallos registrados y rangos válidos de medición."""
from __future__ import annotations

import datetime as dt

from sqlalchemy.orm import Session

from app.models.series import FalloAdquisicion, Medicion

RANGOS_VALIDOS = {
    "latencia_ms": (0, 60_000),
    "perdida_pct": (0, 100),
    "jitter_ms": (0, 60_000),
    "cpu_pct": (0, 100),
    "disponibilidad": (0, 100),
}


def medicion_en_rango(medicion: Medicion) -> bool:
    for campo, (minimo, maximo) in RANGOS_VALIDOS.items():
        valor = getattr(medicion, campo)
        if valor is not None and not (minimo <= valor <= maximo):
            return False
    return True


def listar_fallos(db: Session, elemento_id: int | None, desde: dt.datetime, hasta: dt.datetime) -> list[FalloAdquisicion]:
    q = db.query(FalloAdquisicion).filter(FalloAdquisicion.ts.between(desde, hasta))
    if elemento_id is not None:
        q = q.filter(FalloAdquisicion.elemento_id == elemento_id)
    return q.order_by(FalloAdquisicion.ts.desc()).all()
