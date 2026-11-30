"""Inferencia periódica sobre ventanas aptas. Se abstiene si no son aptas."""
from __future__ import annotations

import datetime as dt

import pandas as pd
from sqlalchemy.orm import Session

from app.config import get_settings
from app.ml.features import construir_features, nombres_features
from app.ml.registry import cargar_modelo
from app.models.inventario import Elemento
from app.models.ml import Modelo, Prediccion
from app.models.series import Medicion
from app.services.windows import construir_ventana


def _ultimas_mediciones(db: Session, elemento_id: int, minutos: int) -> pd.DataFrame:
    desde = dt.datetime.now() - dt.timedelta(minutes=minutos)
    filas = (
        db.query(Medicion)
        .filter(Medicion.elemento_id == elemento_id, Medicion.ts >= desde)
        .order_by(Medicion.ts)
        .all()
    )
    return pd.DataFrame([{
        "elemento_id": m.elemento_id, "ts": m.ts,
        "latencia_ms": float(m.latencia_ms) if m.latencia_ms is not None else None,
        "perdida_pct": float(m.perdida_pct) if m.perdida_pct is not None else None,
        "jitter_ms": float(m.jitter_ms) if m.jitter_ms is not None else None,
        "cpu_pct": float(m.cpu_pct) if m.cpu_pct is not None else None,
        "trafico_in_bps": m.trafico_in_bps, "trafico_out_bps": m.trafico_out_bps,
    } for m in filas])


def inferir_elemento(db: Session, elemento: Elemento) -> Prediccion | None:
    settings = get_settings()
    modelo_row = db.query(Modelo).filter(Modelo.activo.is_(True)).order_by(Modelo.id.desc()).first()
    if not modelo_row:
        return None

    fin = dt.datetime.now()
    inicio = fin - dt.timedelta(minutes=settings.window_min)
    ventana = construir_ventana(db, elemento.id, inicio, fin)

    ts = dt.datetime.now()
    if not ventana.apta:
        pred = Prediccion(
            elemento_id=elemento.id, ventana_id=ventana.id, modelo_id=modelo_row.id, ts=ts,
            probabilidad=None, umbral=float(modelo_row.umbral), horizonte_min=modelo_row.horizonte_min,
            positiva=None, valida=False,
        )
        db.add(pred)
        db.commit()
        db.refresh(pred)
        return pred

    df = _ultimas_mediciones(db, elemento.id, settings.window_min * 3)
    if df.empty:
        return None
    df = construir_features(df.sort_values("ts"))
    fila = df.iloc[[-1]][nombres_features()]

    modelo = cargar_modelo(modelo_row.version)
    probabilidad = float(modelo.predict_proba(fila)[:, 1][0])
    positiva = probabilidad >= float(modelo_row.umbral)

    pred = Prediccion(
        elemento_id=elemento.id, ventana_id=ventana.id, modelo_id=modelo_row.id, ts=ts,
        probabilidad=probabilidad, umbral=float(modelo_row.umbral), horizonte_min=modelo_row.horizonte_min,
        positiva=positiva, valida=True,
    )
    db.add(pred)
    db.commit()
    db.refresh(pred)
    return pred


def inferir_todos(db: Session) -> list[Prediccion]:
    elementos = db.query(Elemento).filter(Elemento.activo.is_(True)).all()
    resultados = []
    for e in elementos:
        pred = inferir_elemento(db, e)
        if pred:
            resultados.append(pred)
    return resultados
