"""Emisión de alertas a partir de episodios y su anticipación respecto al incidente."""
from __future__ import annotations

import datetime as dt

from sqlalchemy.orm import Session

from app.models.episodios import Alerta, Episodio


def emitir_alerta(db: Session, episodio: Episodio, detector: str, horizonte_min: int | None) -> Alerta:
    existente = db.query(Alerta).filter(Alerta.episodio_id == episodio.id, Alerta.detector == detector).first()
    if existente:
        return existente
    alerta = Alerta(
        episodio_id=episodio.id, ts_emision=dt.datetime.now(), detector=detector,
        horizonte_min=horizonte_min, anticipacion_min=None, estado="emitida",
    )
    db.add(alerta)
    db.commit()
    db.refresh(alerta)
    return alerta


def reconocer(db: Session, alerta_id: int) -> Alerta | None:
    alerta = db.get(Alerta, alerta_id)
    if not alerta:
        return None
    alerta.estado = "reconocida"
    db.commit()
    db.refresh(alerta)
    return alerta


def calcular_anticipacion(db: Session, alerta: Alerta, ts_incidente: dt.datetime) -> Alerta:
    alerta.anticipacion_min = round((ts_incidente - alerta.ts_emision).total_seconds() / 60, 2)
    db.commit()
    db.refresh(alerta)
    return alerta
