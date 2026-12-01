from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db import get_db
from app.models.episodios import Alerta, Episodio, Incidente
from app.services.alerts import calcular_anticipacion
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

    # CU-06: la alerta predictiva previa al incidente registra su anticipación.
    alerta = (
        db.query(Alerta)
        .join(Episodio, Episodio.id == Alerta.episodio_id)
        .filter(Episodio.elemento_id == incidente.elemento_id, Alerta.detector == "ml", Alerta.ts_emision <= incidente.inicio)
        .order_by(Alerta.ts_emision.desc())
        .first()
    )
    if alerta:
        calcular_anticipacion(db, alerta, incidente.inicio)
        incidente.con_alerta = True
        incidente.alerta_id = alerta.id
        db.commit()
        db.refresh(incidente)
    return incidente
