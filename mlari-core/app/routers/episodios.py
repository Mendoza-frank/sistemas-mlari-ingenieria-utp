from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db import get_db
from app.models.atencion import Atencion, Cierre
from app.models.diagnostico import Diagnostico
from app.models.episodios import Alerta, Episodio
from app.models.ml import Prediccion
from app.models.recuperacion import Intervencion
from app.schemas.episodios import (
    EpisodioAtencion, EpisodioCerrar, EpisodioDetalle, EpisodioEscalar, EpisodioSalida, LineaTiempoItem,
)
from app.schemas.recuperacion import DecidirSolicitud, DecisionResultado, IntervencionSalida
from app.security import rol_administrador, rol_operador, rol_tecnico
from app.services import escalation
from app.services.audit import registrar as auditar
from app.recovery.decision_engine import decidir as decidir_motor

router = APIRouter(prefix="/episodios", tags=["episodios"])


@router.get("", response_model=list[EpisodioSalida], dependencies=[Depends(rol_operador)])
def listar(estado: str | None = None, elemento_id: int | None = None, db: Session = Depends(get_db)):
    q = db.query(Episodio)
    if estado:
        q = q.filter(Episodio.estado == estado)
    if elemento_id is not None:
        q = q.filter(Episodio.elemento_id == elemento_id)
    return q.order_by(Episodio.id.desc()).all()


@router.get("/{episodio_id}", response_model=EpisodioDetalle, dependencies=[Depends(rol_operador)])
def detalle(episodio_id: int, db: Session = Depends(get_db)):
    episodio = db.get(Episodio, episodio_id)
    if not episodio:
        raise HTTPException(status_code=404, detail="Episodio no encontrado")

    linea = []
    if episodio.prediccion_inicial_id:
        p = db.get(Prediccion, episodio.prediccion_inicial_id)
        if p:
            linea.append(LineaTiempoItem(tipo="prediccion", ts=p.ts, detalle={"probabilidad": float(p.probabilidad) if p.probabilidad else None}))
    for a in db.query(Alerta).filter(Alerta.episodio_id == episodio_id).all():
        linea.append(LineaTiempoItem(tipo="alerta", ts=a.ts_emision, detalle={"detector": a.detector, "estado": a.estado}))
    for d in db.query(Diagnostico).filter(Diagnostico.episodio_id == episodio_id).all():
        linea.append(LineaTiempoItem(tipo="diagnostico", ts=d.ts, detalle={"proveedor": d.proveedor, "confianza": float(d.confianza)}))
    for i in db.query(Intervencion).filter(Intervencion.episodio_id == episodio_id).all():
        linea.append(LineaTiempoItem(tipo="intervencion", ts=i.ts_inicio or episodio.inicio, detalle={"estado": i.estado}))
    for at in db.query(Atencion).filter(Atencion.episodio_id == episodio_id).all():
        linea.append(LineaTiempoItem(tipo="atencion", ts=at.ts, detalle={"tecnico": at.tecnico}))
    for c in db.query(Cierre).filter(Cierre.episodio_id == episodio_id).all():
        linea.append(LineaTiempoItem(tipo="cierre", ts=c.ts, detalle={"causa": c.causa}))
    linea.sort(key=lambda x: x.ts)

    return EpisodioDetalle(**EpisodioSalida.model_validate(episodio).model_dump(), linea_tiempo=linea)


@router.post("/{episodio_id}/diagnosticar", dependencies=[Depends(rol_operador)])
def diagnosticar(episodio_id: int, db: Session = Depends(get_db)):
    from app.routers.diagnostico import ejecutar_diagnostico

    return ejecutar_diagnostico(db, episodio_id)


@router.post("/{episodio_id}/decidir", response_model=DecisionResultado, dependencies=[Depends(rol_tecnico)])
def decidir(episodio_id: int, solicitud: DecidirSolicitud, db: Session = Depends(get_db)):
    procede, motivo, intervencion = decidir_motor(db, episodio_id, solicitud.interfaz)
    return DecisionResultado(procede=procede, motivo=motivo, intervencion=intervencion)


@router.post("/{episodio_id}/escalar", response_model=EpisodioSalida, dependencies=[Depends(rol_operador)])
def escalar(episodio_id: int, datos: EpisodioEscalar, db: Session = Depends(get_db)):
    episodio = escalation.escalar(db, episodio_id, datos.motivo, datos.usuario)
    auditar(db, usuario=datos.usuario, rol="Operador", accion="escalar", entidad="episodio", entidad_id=episodio_id, detalle={"motivo": datos.motivo})
    return episodio


@router.post("/{episodio_id}/atencion", dependencies=[Depends(rol_tecnico)])
def atencion(episodio_id: int, datos: EpisodioAtencion, db: Session = Depends(get_db)):
    at = escalation.registrar_atencion(db, episodio_id, datos.tecnico, datos.nota, datos.acciones_manuales)
    auditar(db, usuario=datos.tecnico, rol="Tecnico", accion="atencion", entidad="episodio", entidad_id=episodio_id, detalle={})
    return {"id": at.id, "ts": at.ts}


@router.post("/{episodio_id}/cerrar", dependencies=[Depends(rol_tecnico)])
def cerrar(episodio_id: int, datos: EpisodioCerrar, db: Session = Depends(get_db)):
    try:
        cierre = escalation.cerrar(db, episodio_id, datos.usuario, datos.causa, datos.resolucion, datos.evidencias)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    auditar(db, usuario=datos.usuario, rol="Tecnico", accion="cerrar", entidad="episodio", entidad_id=episodio_id, detalle={"causa": datos.causa})
    return {"id": cierre.id, "ts": cierre.ts}
