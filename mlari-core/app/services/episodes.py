"""Agrupa predicciones/umbral positivos repetidos de un elemento en un episodio."""
from __future__ import annotations

import datetime as dt

from sqlalchemy.orm import Session

from app.models.episodios import Episodio
from app.models.ml import Prediccion


def obtener_o_crear_episodio_abierto(db: Session, elemento_id: int, prediccion: Prediccion | None, ts: dt.datetime) -> Episodio:
    abierto = (
        db.query(Episodio)
        .filter(Episodio.elemento_id == elemento_id, Episodio.estado.in_(["abierto", "diagnosticado", "en_intervencion", "escalado", "en_atencion"]))
        .order_by(Episodio.id.desc())
        .first()
    )
    if abierto:
        return abierto

    episodio = Episodio(
        elemento_id=elemento_id, inicio=ts, estado="abierto", severidad="media",
        prediccion_inicial_id=prediccion.id if prediccion else None,
        resumen="Predicción positiva repetida" if prediccion else "Detección por umbral",
    )
    db.add(episodio)
    db.commit()
    db.refresh(episodio)
    return episodio


def consolidar_desde_prediccion(db: Session, prediccion: Prediccion) -> Episodio | None:
    if not prediccion.positiva:
        return None
    return obtener_o_crear_episodio_abierto(db, prediccion.elemento_id, prediccion, prediccion.ts)
