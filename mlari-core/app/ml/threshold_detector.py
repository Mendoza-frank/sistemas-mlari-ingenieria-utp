"""Detector de referencia por reglas fijas, independiente del modelo ML."""
from __future__ import annotations

import datetime as dt

from sqlalchemy.orm import Session

from app.models.ml import DetectorUmbral

REGLAS = {
    "latencia_alta": lambda f: (f.get("latencia_ms") or 0) > 150,
    "perdida_alta": lambda f: (f.get("perdida_pct") or 0) > 20,
    "cpu_alta": lambda f: (f.get("cpu_pct") or 0) > 85,
}


def evaluar(fila: dict) -> dict[str, bool]:
    return {nombre: bool(regla(fila)) for nombre, regla in REGLAS.items()}


def registrar(db: Session, elemento_id: int, ts: dt.datetime, fila: dict) -> list[DetectorUmbral]:
    resultados = []
    for regla, positiva in evaluar(fila).items():
        valor = fila.get({"latencia_alta": "latencia_ms", "perdida_alta": "perdida_pct", "cpu_alta": "cpu_pct"}[regla])
        row = DetectorUmbral(elemento_id=elemento_id, ts=ts, regla=regla, valor=valor, positiva=positiva)
        db.add(row)
        resultados.append(row)
    db.commit()
    return resultados
