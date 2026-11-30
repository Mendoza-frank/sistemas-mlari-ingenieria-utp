from __future__ import annotations

import datetime as dt

from sqlalchemy import BigInteger, Boolean, DateTime, Enum, ForeignKey, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column

from sqlalchemy.dialects.mysql import DATETIME as MySQLDateTime

from app.db import Base

ESTADO_EPISODIO = Enum(
    "abierto", "diagnosticado", "en_intervencion", "verificado",
    "escalado", "en_atencion", "cerrado", "no_evaluable",
    name="estado_episodio",
)
SEVERIDAD_EPISODIO = Enum("baja", "media", "alta", "critica", name="severidad_episodio")
DETECTOR_ALERTA = Enum("ml", "umbral", name="detector_alerta")
ESTADO_ALERTA = Enum("emitida", "entregada", "reconocida", "descartada", name="estado_alerta")


class Episodio(Base):
    __tablename__ = "episodios"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    elemento_id: Mapped[int] = mapped_column(Integer, ForeignKey("elementos.id"))
    inicio: Mapped[dt.datetime] = mapped_column(MySQLDateTime(fsp=3))
    fin: Mapped[dt.datetime | None] = mapped_column(MySQLDateTime(fsp=3), nullable=True)
    estado: Mapped[str] = mapped_column(ESTADO_EPISODIO, default="abierto")
    severidad: Mapped[str] = mapped_column(SEVERIDAD_EPISODIO, default="media")
    prediccion_inicial_id: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("predicciones.id"), nullable=True)
    resumen: Mapped[str | None] = mapped_column(String(500), nullable=True)
    creado_en: Mapped[dt.datetime] = mapped_column(DateTime, server_default=func.now())


class Alerta(Base):
    __tablename__ = "alertas"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    episodio_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("episodios.id"))
    ts_emision: Mapped[dt.datetime] = mapped_column(MySQLDateTime(fsp=3))
    detector: Mapped[str] = mapped_column(DETECTOR_ALERTA)
    horizonte_min: Mapped[int | None] = mapped_column(Integer, nullable=True)
    anticipacion_min: Mapped[int | None] = mapped_column(Integer, nullable=True)
    estado: Mapped[str] = mapped_column(ESTADO_ALERTA, default="emitida")
    creado_en: Mapped[dt.datetime] = mapped_column(DateTime, server_default=func.now())


class Incidente(Base):
    __tablename__ = "incidentes"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    elemento_id: Mapped[int] = mapped_column(Integer, ForeignKey("elementos.id"))
    inicio: Mapped[dt.datetime] = mapped_column(MySQLDateTime(fsp=3))
    fin: Mapped[dt.datetime | None] = mapped_column(MySQLDateTime(fsp=3), nullable=True)
    tipo: Mapped[str] = mapped_column(String(64))
    con_alerta: Mapped[bool] = mapped_column(Boolean, default=False)
    alerta_id: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("alertas.id"), nullable=True)
    fuente: Mapped[str] = mapped_column(String(64), default="colector")
    creado_en: Mapped[dt.datetime] = mapped_column(DateTime, server_default=func.now())
