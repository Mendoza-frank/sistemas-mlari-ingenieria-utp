from __future__ import annotations

import datetime as dt

from sqlalchemy import JSON, BigInteger, Boolean, DateTime, Enum, ForeignKey, Integer, Numeric, String, func
from sqlalchemy.orm import Mapped, mapped_column

from sqlalchemy.dialects.mysql import DATETIME as MySQLDateTime

from app.db import Base
from app.models.inventario import ORIGEN_DATO


class Modelo(Base):
    __tablename__ = "modelos"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    version: Mapped[str] = mapped_column(String(32), unique=True)
    algoritmo: Mapped[str] = mapped_column(String(32), default="xgboost")
    variables: Mapped[dict] = mapped_column(JSON)
    horizonte_min: Mapped[int] = mapped_column(Integer)
    umbral: Mapped[float] = mapped_column(Numeric(5, 4))
    parametros: Mapped[dict] = mapped_column(JSON)
    metricas_validacion: Mapped[dict] = mapped_column(JSON)
    metricas_reservado: Mapped[dict] = mapped_column(JSON)
    fecha_entrenamiento: Mapped[dt.datetime] = mapped_column(DateTime)
    datos_origen: Mapped[str] = mapped_column(ORIGEN_DATO)
    activo: Mapped[bool] = mapped_column(Boolean, default=False)
    creado_en: Mapped[dt.datetime] = mapped_column(DateTime, server_default=func.now())


class Prediccion(Base):
    __tablename__ = "predicciones"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    elemento_id: Mapped[int] = mapped_column(Integer, ForeignKey("elementos.id"))
    ventana_id: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("ventanas.id"), nullable=True)
    modelo_id: Mapped[int] = mapped_column(Integer, ForeignKey("modelos.id"))
    ts: Mapped[dt.datetime] = mapped_column(MySQLDateTime(fsp=3))
    probabilidad: Mapped[float | None] = mapped_column(Numeric(6, 5), nullable=True)
    umbral: Mapped[float] = mapped_column(Numeric(5, 4))
    horizonte_min: Mapped[int] = mapped_column(Integer)
    positiva: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    valida: Mapped[bool] = mapped_column(Boolean, default=True)
    creado_en: Mapped[dt.datetime] = mapped_column(DateTime, server_default=func.now())


class DetectorUmbral(Base):
    __tablename__ = "detector_umbral"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    elemento_id: Mapped[int] = mapped_column(Integer, ForeignKey("elementos.id"))
    ts: Mapped[dt.datetime] = mapped_column(MySQLDateTime(fsp=3))
    regla: Mapped[str] = mapped_column(String(64))
    valor: Mapped[float | None] = mapped_column(Numeric(12, 4), nullable=True)
    positiva: Mapped[bool] = mapped_column(Boolean)
    creado_en: Mapped[dt.datetime] = mapped_column(DateTime, server_default=func.now())
