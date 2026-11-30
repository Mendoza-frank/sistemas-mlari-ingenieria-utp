"""Registro de auditoría. No se borran registros de auditoría nunca."""
from __future__ import annotations

import datetime as dt
from typing import Any

from sqlalchemy.orm import Session

from app.models.sistema import Auditoria


def registrar(
    db: Session,
    *,
    usuario: str,
    rol: str,
    accion: str,
    entidad: str,
    entidad_id: int | None = None,
    detalle: dict[str, Any] | None = None,
    ts: dt.datetime | None = None,
    commit: bool = True,
) -> Auditoria:
    row = Auditoria(
        ts=ts or dt.datetime.now(),
        usuario=usuario,
        rol=rol,
        accion=accion,
        entidad=entidad,
        entidad_id=entidad_id,
        detalle=detalle,
    )
    db.add(row)
    if commit:
        db.commit()
        db.refresh(row)
    return row
