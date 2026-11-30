from __future__ import annotations

import datetime as dt

from pydantic import BaseModel, ConfigDict


class EpisodioSalida(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    elemento_id: int
    inicio: dt.datetime
    fin: dt.datetime | None
    estado: str
    severidad: str
    prediccion_inicial_id: int | None
    resumen: str | None


class AlertaSalida(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    episodio_id: int
    ts_emision: dt.datetime
    detector: str
    horizonte_min: int | None
    anticipacion_min: int | None
    estado: str


class AlertaReconocer(BaseModel):
    usuario: str


class IncidenteSalida(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    elemento_id: int
    inicio: dt.datetime
    fin: dt.datetime | None
    tipo: str
    con_alerta: bool
    alerta_id: int | None
    fuente: str


class IncidenteCrear(BaseModel):
    elemento_id: int
    inicio: dt.datetime
    fin: dt.datetime | None = None
    tipo: str
    con_alerta: bool = False
    alerta_id: int | None = None
    fuente: str = "manual"


class EpisodioEscalar(BaseModel):
    motivo: str
    usuario: str


class EpisodioAtencion(BaseModel):
    tecnico: str
    nota: str
    acciones_manuales: str | None = None


class EpisodioCerrar(BaseModel):
    usuario: str
    causa: str
    resolucion: str
    evidencias: list[str]


class LineaTiempoItem(BaseModel):
    tipo: str
    ts: dt.datetime
    detalle: dict


class EpisodioDetalle(EpisodioSalida):
    linea_tiempo: list[LineaTiempoItem]
