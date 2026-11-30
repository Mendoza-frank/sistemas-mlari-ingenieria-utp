"""Entrenamiento XGBoost con partición cronológica train/validación/reservado.
El periodo reservado NUNCA se usa para elegir variables, parámetros ni umbral.
"""
from __future__ import annotations

import datetime as dt

import numpy as np
import pandas as pd
from sklearn.metrics import f1_score, precision_score, recall_score
from sqlalchemy.orm import Session
from xgboost import XGBClassifier

from app.config import get_settings
from app.ml.features import construir_features, nombres_features
from app.ml.registry import guardar_modelo
from app.models.inventario import Elemento
from app.models.ml import Modelo
from app.models.series import Medicion


def _cargar_dataframe(db: Session, datos_origen: str) -> pd.DataFrame:
    q = (
        db.query(Medicion, Elemento.codigo, Elemento.tipo)
        .join(Elemento, Elemento.id == Medicion.elemento_id)
        .filter(Medicion.origen == datos_origen)
        .order_by(Medicion.elemento_id, Medicion.ts)
    )
    filas = []
    for medicion, codigo, tipo in q.all():
        filas.append({
            "elemento_id": medicion.elemento_id, "codigo": codigo, "ts": medicion.ts,
            "latencia_ms": float(medicion.latencia_ms) if medicion.latencia_ms is not None else None,
            "perdida_pct": float(medicion.perdida_pct) if medicion.perdida_pct is not None else None,
            "jitter_ms": float(medicion.jitter_ms) if medicion.jitter_ms is not None else None,
            "cpu_pct": float(medicion.cpu_pct) if medicion.cpu_pct is not None else None,
            "trafico_in_bps": medicion.trafico_in_bps, "trafico_out_bps": medicion.trafico_out_bps,
        })
    return pd.DataFrame(filas)


def _etiquetar(df: pd.DataFrame, horizonte_muestras: int) -> pd.DataFrame:
    df = df.sort_values(["elemento_id", "ts"]).reset_index(drop=True)
    df["falla"] = (df["perdida_pct"].fillna(0) >= 100).astype(int)
    df["objetivo"] = 0
    for elemento_id, grupo in df.groupby("elemento_id"):
        idx = grupo.index
        falla_futura = grupo["falla"].shift(-1).rolling(horizonte_muestras, min_periods=1).max().shift(-(horizonte_muestras - 1)).fillna(0)
        df.loc[idx, "objetivo"] = (falla_futura > 0).astype(int).values
    return df


def entrenar(db: Session, datos_origen: str = "SINTETICO", horizonte_min: int | None = None) -> Modelo:
    settings = get_settings()
    horizonte_min = horizonte_min or settings.horizon_min
    df = _cargar_dataframe(db, datos_origen)
    if df.empty:
        raise ValueError(f"No hay mediciones con origen={datos_origen} para entrenar")

    intervalo_min = 60  # dataset sintético horario (ver generate_synthetic.py)
    horizonte_muestras = max(1, round(horizonte_min / intervalo_min))

    partes = []
    for _, grupo in df.groupby("elemento_id"):
        grupo = construir_features(grupo.sort_values("ts"))
        partes.append(grupo)
    df = pd.concat(partes).reset_index(drop=True)
    df = _etiquetar(df, horizonte_muestras)

    features = nombres_features()
    df = df.dropna(subset=features)

    n = len(df)
    corte_train = int(n * 0.70)
    corte_val = int(n * 0.85)
    margen = horizonte_muestras + 1
    train = df.iloc[:max(1, corte_train - margen)]
    val = df.iloc[corte_train:corte_val]
    reservado = df.iloc[corte_val:]

    X_train, y_train = train[features], train["objetivo"]
    X_val, y_val = val[features], val["objetivo"]
    X_res, y_res = reservado[features], reservado["objetivo"]

    pos = max(1, int(y_train.sum()))
    neg = max(1, int((y_train == 0).sum()))
    modelo_xgb = XGBClassifier(
        n_estimators=150, max_depth=4, learning_rate=0.1,
        scale_pos_weight=neg / pos, eval_metric="logloss", use_label_encoder=False,
    )
    modelo_xgb.fit(X_train, y_train)

    probs_val = modelo_xgb.predict_proba(X_val)[:, 1] if len(X_val) else np.array([])
    mejor_umbral, mejor_f1 = 0.5, -1.0
    for umbral in np.arange(0.1, 0.91, 0.05):
        if len(probs_val) == 0:
            break
        pred = (probs_val >= umbral).astype(int)
        f1 = f1_score(y_val, pred, zero_division=0)
        if f1 > mejor_f1:
            mejor_f1, mejor_umbral = f1, float(umbral)

    def metricas(X, y, umbral):
        if len(X) == 0:
            return {"n": 0, "recall": None, "precision": None, "f1": None}
        probs = modelo_xgb.predict_proba(X)[:, 1]
        pred = (probs >= umbral).astype(int)
        return {
            "n": int(len(X)),
            "recall": round(float(recall_score(y, pred, zero_division=0)), 4),
            "precision": round(float(precision_score(y, pred, zero_division=0)), 4),
            "f1": round(float(f1_score(y, pred, zero_division=0)), 4),
            "positivos_reales": int(y.sum()),
        }

    metricas_val = metricas(X_val, y_val, mejor_umbral)
    metricas_res = metricas(X_res, y_res, mejor_umbral)

    version = dt.datetime.now().strftime("v%Y%m%d%H%M%S")
    guardar_modelo(version, modelo_xgb)

    db.query(Modelo).update({Modelo.activo: False})
    modelo_row = Modelo(
        version=version, algoritmo="xgboost", variables=features,
        horizonte_min=horizonte_min, umbral=mejor_umbral,
        parametros={"n_estimators": 150, "max_depth": 4, "learning_rate": 0.1, "scale_pos_weight": neg / pos},
        metricas_validacion=metricas_val, metricas_reservado=metricas_res,
        fecha_entrenamiento=dt.datetime.now(), datos_origen=datos_origen, activo=True,
    )
    db.add(modelo_row)
    db.commit()
    db.refresh(modelo_row)
    return modelo_row
