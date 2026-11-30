from __future__ import annotations

import datetime as dt

from sqlalchemy import BigInteger, Boolean, DateTime, Enum, ForeignKey, Integer, Numeric, String, func
from sqlalchemy.orm import Mapped, mapped_column

from sqlalchemy.dialects.mysql import DATETIME as MySQLDateTime

from app.db import Base
from app.models.inventario import ORIGEN_DATO

FUENTE_MEDICION = Enum("snmp", "icmp", "cacti", "csv", name="fuente_medicion")


class Medicion(Base):
    __tablename__ = "mediciones"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    elemento_id: Mapped[int] = mapped_column(Integer, ForeignKey("elementos.id"))
    ts: Mapped[dt.datetime] = mapped_column(MySQLDateTime(fsp=3))
    latencia_ms: Mapped[float | None] = mapped_column(Numeric(10, 3), nullable=True)
    perdida_pct: Mapped[float | None] = mapped_column(Numeric(5, 2), nullable=True)
    jitter_ms: Mapped[float | None] = mapped_column(Numeric(10, 3), nullable=True)
    trafico_in_bps: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    trafico_out_bps: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    cpu_pct: Mapped[float | None] = mapped_column(Numeric(5, 2), nullable=True)
    disponibilidad: Mapped[float | None] = mapped_column(Numeric(5, 2), nullable=True)
    fuente: Mapped[str] = mapped_column(FUENTE_MEDICION)
    origen: Mapped[str] = mapped_column(ORIGEN_DATO)
    creado_en: Mapped[dt.datetime] = mapped_column(DateTime, server_default=func.now())


class FalloAdquisicion(Base):
    __tablename__ = "fallos_adquisicion"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    elemento_id: Mapped[int] = mapped_column(Integer, ForeignKey("elementos.id"))
    ts: Mapped[dt.datetime] = mapped_column(MySQLDateTime(fsp=3))
    fuente: Mapped[str] = mapped_column(FUENTE_MEDICION)
    error: Mapped[str] = mapped_column(String(255))
    creado_en: Mapped[dt.datetime] = mapped_column(DateTime, server_default=func.now())


class Ventana(Base):
    __tablename__ = "ventanas"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    elemento_id: Mapped[int] = mapped_column(Integer, ForeignKey("elementos.id"))
    inicio: Mapped[dt.datetime] = mapped_column(MySQLDateTime(fsp=3))
    fin: Mapped[dt.datetime] = mapped_column(MySQLDateTime(fsp=3))
    completitud_pct: Mapped[float] = mapped_column(Numeric(5, 2))
    apta: Mapped[bool] = mapped_column(Boolean)
    motivo_rechazo: Mapped[str | None] = mapped_column(String(255), nullable=True)
    creado_en: Mapped[dt.datetime] = mapped_column(DateTime, server_default=func.now())
