from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db import get_db
from app.models.inventario import Elemento
from app.schemas.inventario import ElementoActualizar, ElementoCrear, ElementoSalida
from app.security import rol_administrador, rol_operador

router = APIRouter(prefix="/elementos", tags=["elementos"])


@router.get("", response_model=list[ElementoSalida], dependencies=[Depends(rol_operador)])
def listar_elementos(db: Session = Depends(get_db)) -> list[Elemento]:
    return db.query(Elemento).order_by(Elemento.id).all()


@router.get("/{elemento_id}", response_model=ElementoSalida, dependencies=[Depends(rol_operador)])
def obtener_elemento(elemento_id: int, db: Session = Depends(get_db)) -> Elemento:
    elemento = db.get(Elemento, elemento_id)
    if not elemento:
        raise HTTPException(status_code=404, detail="Elemento no encontrado")
    return elemento


@router.post("", response_model=ElementoSalida, status_code=201, dependencies=[Depends(rol_administrador)])
def crear_elemento(datos: ElementoCrear, db: Session = Depends(get_db)) -> Elemento:
    if db.query(Elemento).filter(Elemento.codigo == datos.codigo).first():
        raise HTTPException(status_code=409, detail="El código ya existe")
    elemento = Elemento(**datos.model_dump())
    db.add(elemento)
    db.commit()
    db.refresh(elemento)
    return elemento


@router.put("/{elemento_id}", response_model=ElementoSalida, dependencies=[Depends(rol_administrador)])
def actualizar_elemento(elemento_id: int, datos: ElementoActualizar, db: Session = Depends(get_db)) -> Elemento:
    elemento = db.get(Elemento, elemento_id)
    if not elemento:
        raise HTTPException(status_code=404, detail="Elemento no encontrado")
    for campo, valor in datos.model_dump(exclude_unset=True).items():
        setattr(elemento, campo, valor)
    db.commit()
    db.refresh(elemento)
    return elemento
