from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db import get_db
from app.models.episodios import Alerta
from app.schemas.episodios import AlertaReconocer, AlertaSalida
from app.security import rol_operador
from app.services import alerts

router = APIRouter(prefix="/alertas", tags=["alertas"])


@router.get("", response_model=list[AlertaSalida], dependencies=[Depends(rol_operador)])
def listar(episodio_id: int | None = None, db: Session = Depends(get_db)):
    q = db.query(Alerta)
    if episodio_id is not None:
        q = q.filter(Alerta.episodio_id == episodio_id)
    return q.order_by(Alerta.ts_emision.desc()).all()


@router.post("/{alerta_id}/reconocer", response_model=AlertaSalida, dependencies=[Depends(rol_operador)])
def reconocer(alerta_id: int, _: AlertaReconocer, db: Session = Depends(get_db)):
    alerta = alerts.reconocer(db, alerta_id)
    if not alerta:
        raise HTTPException(status_code=404, detail="Alerta no encontrada")
    return alerta
