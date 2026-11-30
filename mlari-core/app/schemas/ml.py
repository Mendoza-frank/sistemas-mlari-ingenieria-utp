from __future__ import annotations

import datetime as dt
from typing import Any

from pydantic import BaseModel, ConfigDict


class ModeloSalida(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    version: str
    algoritmo: str
    variables: list[str]
    horizonte_min: int
    umbral: float
    parametros: dict[str, Any]
    metricas_validacion: dict[str, Any]
    metricas_reservado: dict[str, Any]
    fecha_entrenamiento: dt.datetime
    datos_origen: str
    activo: bool


class EntrenarSolicitud(BaseModel):
    datos_origen: str = "SINTETICO"
    horizonte_min: int | None = None


class PrediccionSalida(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    elemento_id: int
    modelo_id: int
    ts: dt.datetime
    probabilidad: float | None
    umbral: float
    horizonte_min: int
    positiva: bool | None
    valida: bool


class DetectorUmbralSalida(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    elemento_id: int
    ts: dt.datetime
    regla: str
    valor: float | None
    positiva: bool
