from __future__ import annotations

import datetime as dt

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.db import get_db
from app.models.series import Medicion
from app.schemas.series import MedicionSalida
from app.security import rol_operador

router = APIRouter(prefix="/mediciones", tags=["mediciones"])


@router.get("", response_model=list[MedicionSalida], dependencies=[Depends(rol_operador)])
def listar_mediciones(
    elemento_id: int | None = None,
    desde: dt.datetime | None = Query(default=None),
    hasta: dt.datetime | None = Query(default=None),
    limite: int = Query(default=500, le=5000),
    db: Session = Depends(get_db),
) -> list[Medicion]:
    hasta = hasta or dt.datetime.now()
    desde = desde or (hasta - dt.timedelta(hours=1))
    q = db.query(Medicion).filter(Medicion.ts.between(desde, hasta))
    if elemento_id is not None:
        q = q.filter(Medicion.elemento_id == elemento_id)
    return q.order_by(Medicion.ts.desc()).limit(limite).all()
