from __future__ import annotations

import datetime as dt

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.db import get_db
from app.models.series import Ventana
from app.schemas.series import FalloAdquisicionSalida, VentanaSalida
from app.security import rol_operador
from app.services.quality import listar_fallos

router = APIRouter(prefix="/calidad", tags=["calidad"])


@router.get("/fallos", response_model=list[FalloAdquisicionSalida], dependencies=[Depends(rol_operador)])
def fallos(
    elemento_id: int | None = None,
    desde: dt.datetime | None = Query(default=None),
    hasta: dt.datetime | None = Query(default=None),
    db: Session = Depends(get_db),
):
    hasta = hasta or dt.datetime.now()
    desde = desde or (hasta - dt.timedelta(hours=24))
    return listar_fallos(db, elemento_id, desde, hasta)


@router.get("/ventanas", response_model=list[VentanaSalida], dependencies=[Depends(rol_operador)])
def ventanas(
    elemento_id: int | None = None,
    solo_rechazadas: bool = False,
    limite: int = Query(default=200, le=2000),
    db: Session = Depends(get_db),
):
    q = db.query(Ventana)
    if elemento_id is not None:
        q = q.filter(Ventana.elemento_id == elemento_id)
    if solo_rechazadas:
        q = q.filter(Ventana.apta.is_(False))
    return q.order_by(Ventana.inicio.desc()).limit(limite).all()
