from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db import get_db
from app.models.recuperacion import CatalogoAccion
from app.schemas.recuperacion import CatalogoAccionActualizar, CatalogoAccionSalida
from app.security import rol_administrador, rol_operador

router = APIRouter(prefix="/acciones", tags=["acciones"])


@router.get("", response_model=list[CatalogoAccionSalida], dependencies=[Depends(rol_operador)])
def listar(db: Session = Depends(get_db)):
    return db.query(CatalogoAccion).order_by(CatalogoAccion.id).all()


@router.put("/{accion_id}", response_model=CatalogoAccionSalida, dependencies=[Depends(rol_administrador)])
def actualizar(accion_id: int, datos: CatalogoAccionActualizar, db: Session = Depends(get_db)):
    accion = db.get(CatalogoAccion, accion_id)
    if not accion:
        raise HTTPException(status_code=404, detail="Acción no encontrada")
    for campo, valor in datos.model_dump(exclude_unset=True).items():
        setattr(accion, campo, valor)
    db.commit()
    db.refresh(accion)
    return accion
