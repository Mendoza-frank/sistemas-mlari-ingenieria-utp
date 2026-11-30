from __future__ import annotations

import datetime as dt

from sqlalchemy import JSON, BigInteger, DateTime, ForeignKey, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from sqlalchemy.dialects.mysql import DATETIME as MySQLDateTime

from app.db import Base


class Atencion(Base):
    __tablename__ = "atenciones"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    episodio_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("episodios.id"))
    tecnico: Mapped[str] = mapped_column(String(64))
    nota: Mapped[str] = mapped_column(Text)
    acciones_manuales: Mapped[str | None] = mapped_column(Text, nullable=True)
    ts: Mapped[dt.datetime] = mapped_column(MySQLDateTime(fsp=3))
    creado_en: Mapped[dt.datetime] = mapped_column(DateTime, server_default=func.now())


class Cierre(Base):
    __tablename__ = "cierres"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    episodio_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("episodios.id"), unique=True)
    usuario: Mapped[str] = mapped_column(String(64))
    causa: Mapped[str] = mapped_column(String(255))
    resolucion: Mapped[str] = mapped_column(Text)
    evidencias: Mapped[list] = mapped_column(JSON)
    ts: Mapped[dt.datetime] = mapped_column(MySQLDateTime(fsp=3))
    creado_en: Mapped[dt.datetime] = mapped_column(DateTime, server_default=func.now())
