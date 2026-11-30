from __future__ import annotations

import datetime as dt

from sqlalchemy import JSON, BigInteger, DateTime, ForeignKey, Integer, Numeric, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from sqlalchemy.dialects.mysql import DATETIME as MySQLDateTime

from app.db import Base


class Diagnostico(Base):
    __tablename__ = "diagnosticos"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    episodio_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("episodios.id"))
    proveedor: Mapped[str] = mapped_column(String(32))
    modelo_llm: Mapped[str] = mapped_column(String(64))
    hechos: Mapped[list] = mapped_column(JSON)
    hipotesis: Mapped[list] = mapped_column(JSON)
    limitaciones: Mapped[list] = mapped_column(JSON)
    accion_recomendada_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("catalogo_acciones.id"), nullable=True)
    confianza: Mapped[float] = mapped_column(Numeric(5, 4))
    respuesta_cruda: Mapped[str] = mapped_column(Text)
    ts: Mapped[dt.datetime] = mapped_column(MySQLDateTime(fsp=3))
    creado_en: Mapped[dt.datetime] = mapped_column(DateTime, server_default=func.now())
