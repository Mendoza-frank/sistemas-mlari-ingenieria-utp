from __future__ import annotations

import datetime as dt

from pydantic import BaseModel, ConfigDict


class ElementoBase(BaseModel):
    codigo: str
    nombre: str
    tipo: str
    ip: str | None = None
    snmp_community_ref: str | None = None
    ssh_ref: str | None = None
    modo: str = "simulado"
    activo: bool = True
    origen: str = "LABORATORIO"
    cacti_host_id: int | None = None


class ElementoCrear(ElementoBase):
    pass


class ElementoActualizar(BaseModel):
    nombre: str | None = None
    ip: str | None = None
    modo: str | None = None
    activo: bool | None = None


class ElementoSalida(ElementoBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    creado_en: dt.datetime
