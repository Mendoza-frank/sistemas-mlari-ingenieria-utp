from __future__ import annotations

import datetime as dt

from sqlalchemy import JSON, BigInteger, Boolean, DateTime, Enum, ForeignKey, Integer, SmallInteger, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from sqlalchemy.dialects.mysql import DATETIME as MySQLDateTime

from app.db import Base

TIPO_EQUIPO_ACCION = Enum("router", "switch", "mikrotik", "enlace_wan", "generico", name="tipo_equipo_accion")
RIESGO_ACCION = Enum("bajo", "medio", "alto", name="riesgo_accion")
ESTADO_INTERVENCION = Enum(
    "pendiente", "bloqueada", "ejecutando", "exitosa", "fallida", "revertida", "indeterminada",
    name="estado_intervencion",
)
INICIADO_POR = Enum("motor", "tecnico", name="iniciado_por")


class CatalogoAccion(Base):
    __tablename__ = "catalogo_acciones"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    codigo: Mapped[str] = mapped_column(String(48), unique=True)
    nombre: Mapped[str] = mapped_column(String(128))
    tipo_equipo: Mapped[str] = mapped_column(TIPO_EQUIPO_ACCION)
    plantilla_comandos: Mapped[list] = mapped_column(JSON)
    plantilla_reversion: Mapped[list] = mapped_column(JSON)
    precondiciones: Mapped[list] = mapped_column(JSON)
    verificacion: Mapped[list] = mapped_column(JSON)
    riesgo: Mapped[str] = mapped_column(RIESGO_ACCION, default="medio")
    autorizada: Mapped[bool] = mapped_column(Boolean, default=False)
    max_reintentos: Mapped[int] = mapped_column(SmallInteger, default=2)
    creado_en: Mapped[dt.datetime] = mapped_column(DateTime, server_default=func.now())


class Intervencion(Base):
    __tablename__ = "intervenciones"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    episodio_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("episodios.id"))
    accion_id: Mapped[int] = mapped_column(Integer, ForeignKey("catalogo_acciones.id"))
    estado: Mapped[str] = mapped_column(ESTADO_INTERVENCION, default="pendiente")
    intento: Mapped[int] = mapped_column(SmallInteger, default=1)
    idempotency_key: Mapped[str] = mapped_column(String(64), unique=True)
    iniciado_por: Mapped[str] = mapped_column(INICIADO_POR, default="motor")
    ts_inicio: Mapped[dt.datetime | None] = mapped_column(MySQLDateTime(fsp=3), nullable=True)
    ts_fin: Mapped[dt.datetime | None] = mapped_column(MySQLDateTime(fsp=3), nullable=True)
    salida: Mapped[str | None] = mapped_column(Text, nullable=True)
    creado_en: Mapped[dt.datetime] = mapped_column(DateTime, server_default=func.now())


class Respaldo(Base):
    __tablename__ = "respaldos"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    intervencion_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("intervenciones.id"))
    elemento_id: Mapped[int] = mapped_column(Integer, ForeignKey("elementos.id"))
    contenido: Mapped[str] = mapped_column(Text)
    hash: Mapped[str] = mapped_column(String(64))
    ts: Mapped[dt.datetime] = mapped_column(MySQLDateTime(fsp=3))
    creado_en: Mapped[dt.datetime] = mapped_column(DateTime, server_default=func.now())


class Verificacion(Base):
    __tablename__ = "verificaciones"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    intervencion_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("intervenciones.id"))
    criterio: Mapped[str] = mapped_column(String(64))
    resultado: Mapped[bool] = mapped_column(Boolean)
    valor: Mapped[str | None] = mapped_column(String(255), nullable=True)
    ts: Mapped[dt.datetime] = mapped_column(MySQLDateTime(fsp=3))
    creado_en: Mapped[dt.datetime] = mapped_column(DateTime, server_default=func.now())
