from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db import get_db
from app.models.ml import DetectorUmbral, Prediccion
from app.schemas.ml import DetectorUmbralSalida, PrediccionSalida
from app.security import rol_operador

router = APIRouter(tags=["predicciones"])


@router.get("/predicciones", response_model=list[PrediccionSalida], dependencies=[Depends(rol_operador)])
def listar(elemento_id: int | None = None, limite: int = 200, db: Session = Depends(get_db)):
    q = db.query(Prediccion)
    if elemento_id is not None:
        q = q.filter(Prediccion.elemento_id == elemento_id)
    return q.order_by(Prediccion.ts.desc()).limit(limite).all()


@router.get("/umbral/resultados", response_model=list[DetectorUmbralSalida], dependencies=[Depends(rol_operador)])
def umbral(elemento_id: int | None = None, limite: int = 200, db: Session = Depends(get_db)):
    q = db.query(DetectorUmbral)
    if elemento_id is not None:
        q = q.filter(DetectorUmbral.elemento_id == elemento_id)
    return q.order_by(DetectorUmbral.ts.desc()).limit(limite).all()
