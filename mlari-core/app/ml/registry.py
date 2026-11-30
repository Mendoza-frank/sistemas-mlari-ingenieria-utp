"""Versionado simple de modelos: un archivo joblib por versión en models_store/."""
from __future__ import annotations

from pathlib import Path

import joblib

MODELS_STORE = Path(__file__).resolve().parents[2] / "models_store"
MODELS_STORE.mkdir(exist_ok=True)


def guardar_modelo(version: str, modelo) -> str:
    path = MODELS_STORE / f"{version}.joblib"
    joblib.dump(modelo, path)
    return str(path)


def cargar_modelo(version: str):
    path = MODELS_STORE / f"{version}.joblib"
    return joblib.load(path)
