from __future__ import annotations

import datetime as dt
from typing import Any

from pydantic import BaseModel, ConfigDict


class CatalogoAccionSalida(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    codigo: str
    nombre: str
    tipo_equipo: str
    plantilla_comandos: list[str]
    plantilla_reversion: list[str]
    precondiciones: list[str]
    verificacion: list[str]
    riesgo: str
    autorizada: bool
    max_reintentos: int


class CatalogoAccionActualizar(BaseModel):
    autorizada: bool | None = None
    max_reintentos: int | None = None


class IntervencionSalida(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    episodio_id: int
    accion_id: int
    estado: str
    intento: int
    idempotency_key: str
    iniciado_por: str
    ts_inicio: dt.datetime | None
    ts_fin: dt.datetime | None
    salida: str | None


class DecidirSolicitud(BaseModel):
    interfaz: str | None = None


class DecisionResultado(BaseModel):
    procede: bool
    motivo: str
    intervencion: IntervencionSalida | None = None
