from __future__ import annotations

import datetime as dt

from sqlalchemy import JSON, BigInteger, DateTime, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column

from sqlalchemy.dialects.mysql import DATETIME as MySQLDateTime

from app.db import Base


class Configuracion(Base):
    __tablename__ = "configuracion"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    clave: Mapped[str] = mapped_column(String(64), unique=True)
    valor: Mapped[str] = mapped_column(String(255))
    creado_en: Mapped[dt.datetime] = mapped_column(DateTime, server_default=func.now())


class Auditoria(Base):
    __tablename__ = "auditoria"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    ts: Mapped[dt.datetime] = mapped_column(MySQLDateTime(fsp=3))
    usuario: Mapped[str] = mapped_column(String(64))
    rol: Mapped[str] = mapped_column(String(32))
    accion: Mapped[str] = mapped_column(String(64))
    entidad: Mapped[str] = mapped_column(String(64))
    entidad_id: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    detalle: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    creado_en: Mapped[dt.datetime] = mapped_column(DateTime, server_default=func.now())
