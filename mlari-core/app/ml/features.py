"""Variables de entrada del modelo. Misma definición en entrenamiento e inferencia."""
from __future__ import annotations

import pandas as pd

METRICAS_BASE = ["latencia_ms", "perdida_pct", "jitter_ms", "cpu_pct", "trafico_in_bps", "trafico_out_bps"]


def construir_features(df: pd.DataFrame) -> pd.DataFrame:
    """df debe venir ordenado por ts, una fila por muestra de un mismo elemento."""
    out = df.copy()
    for col in METRICAS_BASE:
        if col not in out.columns:
            out[col] = 0.0
        out[col] = out[col].astype(float).fillna(method="ffill").fillna(0.0)
        out[f"{col}_media3"] = out[col].rolling(3, min_periods=1).mean()
        out[f"{col}_std3"] = out[col].rolling(3, min_periods=1).std().fillna(0.0)
        out[f"{col}_lag1"] = out[col].shift(1).fillna(out[col])
        out[f"{col}_lag2"] = out[col].shift(2).fillna(out[col])
        out[f"{col}_pendiente"] = (out[col] - out[col].shift(3)).fillna(0.0)
    return out


def nombres_features() -> list[str]:
    cols = []
    for col in METRICAS_BASE:
        cols += [col, f"{col}_media3", f"{col}_std3", f"{col}_lag1", f"{col}_lag2", f"{col}_pendiente"]
    return cols
