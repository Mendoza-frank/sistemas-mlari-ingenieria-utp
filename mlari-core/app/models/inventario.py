from __future__ import annotations

import datetime as dt

from sqlalchemy import JSON, Boolean, DateTime, Enum, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base

TIPO_ELEMENTO = Enum("router", "switch", "mikrotik", "enlace_wan", name="tipo_elemento")
MODO_ELEMENTO = Enum("real_lab", "simulado", name="modo_elemento")
ORIGEN_DATO = Enum("REAL", "LABORATORIO", "SINTETICO", name="origen_dato")


class Elemento(Base):
    __tablename__ = "elementos"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    codigo: Mapped[str] = mapped_column(String(32), unique=True)
    nombre: Mapped[str] = mapped_column(String(128))
    tipo: Mapped[str] = mapped_column(TIPO_ELEMENTO)
    ip: Mapped[str | None] = mapped_column(String(45), nullable=True)
    snmp_community_ref: Mapped[str | None] = mapped_column(String(64), nullable=True)
    ssh_ref: Mapped[str | None] = mapped_column(String(64), nullable=True)
    modo: Mapped[str] = mapped_column(MODO_ELEMENTO, default="simulado")
    activo: Mapped[bool] = mapped_column(Boolean, default=True)
    origen: Mapped[str] = mapped_column(ORIGEN_DATO, default="LABORATORIO")
    cacti_host_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    creado_en: Mapped[dt.datetime] = mapped_column(DateTime, server_default=func.now())
