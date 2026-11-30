from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db import get_db
from app.ml.train import entrenar
from app.models.ml import Modelo
from app.schemas.ml import EntrenarSolicitud, ModeloSalida
from app.security import rol_administrador, rol_operador

router = APIRouter(prefix="/modelo", tags=["modelo"])


@router.post("/entrenar", response_model=ModeloSalida, dependencies=[Depends(rol_administrador)])
def entrenar_modelo(solicitud: EntrenarSolicitud, db: Session = Depends(get_db)):
    return entrenar(db, datos_origen=solicitud.datos_origen, horizonte_min=solicitud.horizonte_min)


@router.get("/versiones", response_model=list[ModeloSalida], dependencies=[Depends(rol_operador)])
def versiones(db: Session = Depends(get_db)):
    return db.query(Modelo).order_by(Modelo.id.desc()).all()


@router.get("/activo/metricas", response_model=ModeloSalida | None, dependencies=[Depends(rol_operador)])
def activo(db: Session = Depends(get_db)):
    return db.query(Modelo).filter(Modelo.activo.is_(True)).order_by(Modelo.id.desc()).first()
