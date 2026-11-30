from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db import get_db
from app.models.episodios import Incidente
from app.schemas.episodios import IncidenteCrear, IncidenteSalida
from app.security import rol_operador

router = APIRouter(prefix="/incidentes", tags=["incidentes"])


@router.get("", response_model=list[IncidenteSalida], dependencies=[Depends(rol_operador)])
def listar(elemento_id: int | None = None, db: Session = Depends(get_db)):
    q = db.query(Incidente)
    if elemento_id is not None:
        q = q.filter(Incidente.elemento_id == elemento_id)
    return q.order_by(Incidente.inicio.desc()).all()


@router.post("", response_model=IncidenteSalida, status_code=201, dependencies=[Depends(rol_operador)])
def crear(datos: IncidenteCrear, db: Session = Depends(get_db)):
    incidente = Incidente(**datos.model_dump())
    db.add(incidente)
    db.commit()
    db.refresh(incidente)
    return incidente
