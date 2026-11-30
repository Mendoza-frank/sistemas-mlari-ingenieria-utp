from __future__ import annotations

import datetime as dt
from typing import Any

from pydantic import BaseModel, ConfigDict


class ConfiguracionItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    clave: str
    valor: str


class ConfiguracionActualizar(BaseModel):
    clave: str
    valor: str


class AuditoriaSalida(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    ts: dt.datetime
    usuario: str
    rol: str
    accion: str
    entidad: str
    entidad_id: int | None
    detalle: dict[str, Any] | None
