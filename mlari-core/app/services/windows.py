"""Construcción de ventanas temporales y su completitud (usado por ML)."""
from __future__ import annotations

import datetime as dt
import math

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.config import get_settings
from app.models.series import Medicion, Ventana


def construir_ventana(db: Session, elemento_id: int, inicio: dt.datetime, fin: dt.datetime) -> Ventana:
    settings = get_settings()
    total_segundos = (fin - inicio).total_seconds()
    esperadas = max(1, math.floor(total_segundos / settings.poll_interval_sec))

    reales = (
        db.query(func.count(Medicion.id))
        .filter(Medicion.elemento_id == elemento_id, Medicion.ts >= inicio, Medicion.ts < fin)
        .scalar()
    ) or 0

    completitud_pct = round(min(100.0, (reales / esperadas) * 100), 2)
    apta = completitud_pct >= settings.window_min_completeness_pct
    motivo = None if apta else f"completitud {completitud_pct}% < mínimo {settings.window_min_completeness_pct}%"

    ventana = Ventana(
        elemento_id=elemento_id,
        inicio=inicio,
        fin=fin,
        completitud_pct=completitud_pct,
        apta=apta,
        motivo_rechazo=motivo,
    )
    db.add(ventana)
    db.commit()
    db.refresh(ventana)
    return ventana
