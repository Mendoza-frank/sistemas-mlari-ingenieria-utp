from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db import get_db
from app.models.sistema import Auditoria
from app.schemas.sistema import AuditoriaSalida
from app.security import cualquier_rol

router = APIRouter(prefix="/auditoria", tags=["auditoria"])


@router.get("", response_model=list[AuditoriaSalida], dependencies=[Depends(cualquier_rol)])
def listar(entidad: str | None = None, limite: int = 200, db: Session = Depends(get_db)):
    q = db.query(Auditoria)
    if entidad:
        q = q.filter(Auditoria.entidad == entidad)
    return q.order_by(Auditoria.ts.desc()).limit(limite).all()
