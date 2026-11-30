from __future__ import annotations

import datetime as dt

from pydantic import BaseModel, ConfigDict


class MedicionEntrada(BaseModel):
    elemento_id: int
    ts: dt.datetime
    latencia_ms: float | None = None
    perdida_pct: float | None = None
    jitter_ms: float | None = None
    trafico_in_bps: int | None = None
    trafico_out_bps: int | None = None
    cpu_pct: float | None = None
    disponibilidad: float | None = None
    fuente: str
    origen: str


class MedicionSalida(MedicionEntrada):
    model_config = ConfigDict(from_attributes=True)
    id: int


class FalloAdquisicionSalida(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    elemento_id: int
    ts: dt.datetime
    fuente: str
    error: str


class VentanaSalida(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    elemento_id: int
    inicio: dt.datetime
    fin: dt.datetime
    completitud_pct: float
    apta: bool
    motivo_rechazo: str | None = None
