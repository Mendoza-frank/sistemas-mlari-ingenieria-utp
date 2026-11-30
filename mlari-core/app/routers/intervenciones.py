from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db import get_db
from app.models.episodios import Episodio
from app.models.inventario import Elemento
from app.models.recuperacion import CatalogoAccion, Intervencion
from app.recovery.rollback import revertir
from app.recovery.verify import verificar
from app.schemas.recuperacion import IntervencionSalida
from app.security import rol_tecnico
from app.services.audit import registrar as auditar

router = APIRouter(prefix="/intervenciones", tags=["intervenciones"])


@router.get("", response_model=list[IntervencionSalida], dependencies=[Depends(rol_tecnico)])
def listar(episodio_id: int | None = None, db: Session = Depends(get_db)):
    q = db.query(Intervencion)
    if episodio_id is not None:
        q = q.filter(Intervencion.episodio_id == episodio_id)
    return q.order_by(Intervencion.id.desc()).all()


@router.post("/{intervencion_id}/revertir", response_model=IntervencionSalida, dependencies=[Depends(rol_tecnico)])
def revertir_manual(intervencion_id: int, db: Session = Depends(get_db)):
    intervencion = db.get(Intervencion, intervencion_id)
    if not intervencion:
        raise HTTPException(status_code=404, detail="Intervención no encontrada")
    accion = db.get(CatalogoAccion, intervencion.accion_id)
    episodio = db.get(Episodio, intervencion.episodio_id)
    elemento = db.get(Elemento, episodio.elemento_id)

    salida = revertir(elemento, accion, None)
    intervencion.salida = f"{intervencion.salida or ''}\n--ROLLBACK MANUAL--\n{salida}"
    verificaciones = verificar(db, intervencion.id, elemento, accion.verificacion)
    intervencion.estado = "revertida" if any(v.resultado for v in verificaciones) else "indeterminada"
    db.commit()
    db.refresh(intervencion)
    auditar(db, usuario="tecnico", rol="Tecnico", accion="revertir_manual", entidad="intervencion", entidad_id=intervencion_id, detalle={})
    return intervencion
