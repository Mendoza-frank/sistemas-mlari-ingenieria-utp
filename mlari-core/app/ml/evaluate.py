"""Métricas comparables entre el modelo ML y el detector por umbrales."""
from __future__ import annotations

import datetime as dt
import statistics

from sqlalchemy.orm import Session

from app.models.episodios import Incidente
from app.models.ml import DetectorUmbral, Prediccion


def anticipacion_minutos(db: Session, elemento_id: int) -> list[float]:
    incidentes = db.query(Incidente).filter(Incidente.elemento_id == elemento_id).all()
    resultados = []
    for inc in incidentes:
        anterior = (
            db.query(Prediccion)
            .filter(Prediccion.elemento_id == elemento_id, Prediccion.positiva.is_(True), Prediccion.ts < inc.inicio)
            .order_by(Prediccion.ts.desc())
            .first()
        )
        if anterior:
            resultados.append((inc.inicio - anterior.ts).total_seconds() / 60)
    return resultados


def falsas_alertas_por_dia(db: Session, elemento_id: int, desde: dt.datetime, hasta: dt.datetime) -> float:
    positivas = (
        db.query(Prediccion)
        .filter(Prediccion.elemento_id == elemento_id, Prediccion.positiva.is_(True), Prediccion.ts.between(desde, hasta))
        .count()
    )
    incidentes = db.query(Incidente).filter(Incidente.elemento_id == elemento_id, Incidente.inicio.between(desde, hasta)).count()
    falsas = max(0, positivas - incidentes)
    dias = max(1, (hasta - desde).days)
    return round(falsas / dias, 3)


def resumen_comparativo(db: Session, elemento_id: int, desde: dt.datetime, hasta: dt.datetime) -> dict:
    anticipaciones = anticipacion_minutos(db, elemento_id)
    umbral_positivas = (
        db.query(DetectorUmbral)
        .filter(DetectorUmbral.elemento_id == elemento_id, DetectorUmbral.positiva.is_(True), DetectorUmbral.ts.between(desde, hasta))
        .count()
    )
    return {
        "ml": {
            "anticipacion_min_mediana": round(statistics.median(anticipaciones), 2) if anticipaciones else None,
            "falsas_alertas_dia": falsas_alertas_por_dia(db, elemento_id, desde, hasta),
        },
        "umbral": {"positivos_detectados": umbral_positivas},
    }
