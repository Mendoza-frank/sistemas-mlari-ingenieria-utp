from __future__ import annotations

import datetime as dt

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db import get_db
from app.llm.gemini_provider import proveedor_activo
from app.models.diagnostico import Diagnostico
from app.models.episodios import Episodio
from app.models.inventario import Elemento
from app.models.recuperacion import CatalogoAccion
from app.schemas.diagnostico import DiagnosticoSalida
from app.security import rol_operador
from app.services.audit import registrar as auditar
from app.services.escalation import escalar

router = APIRouter(tags=["diagnostico"])


def ejecutar_diagnostico(db: Session, episodio_id: int) -> DiagnosticoSalida:
    episodio = db.get(Episodio, episodio_id)
    if not episodio:
        raise HTTPException(status_code=404, detail="Episodio no encontrado")
    elemento = db.get(Elemento, episodio.elemento_id)

    evidencias = {
        "elemento": {"codigo": elemento.codigo, "tipo": elemento.tipo},
        "episodio": {"inicio": str(episodio.inicio), "severidad": episodio.severidad, "resumen": episodio.resumen},
    }
    codigos = [a.codigo for a in db.query(CatalogoAccion).filter(CatalogoAccion.tipo_equipo.in_([elemento.tipo, "generico"])).all()]

    proveedor = proveedor_activo()
    try:
        salida = proveedor.diagnosticar(evidencias, codigos)
    except Exception:
        escalar(db, episodio_id, "el proveedor LLM no respondió", "motor")
        auditar(db, usuario="motor", rol="motor", accion="diagnostico_fallido", entidad="episodio", entidad_id=episodio_id, detalle={})
        raise HTTPException(status_code=503, detail="El proveedor de diagnóstico no respondió; episodio escalado")

    accion = None
    if salida.accion_recomendada != "escalar":
        accion = db.query(CatalogoAccion).filter(CatalogoAccion.codigo == salida.accion_recomendada).first()

    diagnostico = Diagnostico(
        episodio_id=episodio_id, proveedor=proveedor.nombre, modelo_llm=proveedor.modelo,
        hechos=salida.hechos, hipotesis=salida.hipotesis, limitaciones=salida.limitaciones,
        accion_recomendada_id=accion.id if accion else None, confianza=salida.confianza,
        respuesta_cruda=salida.explicacion, ts=dt.datetime.now(),
    )
    db.add(diagnostico)
    episodio.estado = "diagnosticado"
    db.commit()
    db.refresh(diagnostico)
    auditar(db, usuario="motor", rol="motor", accion="diagnostico", entidad="episodio", entidad_id=episodio_id, detalle={"proveedor": proveedor.nombre})
    return diagnostico


@router.get("/episodios/{episodio_id}/diagnosticos", response_model=list[DiagnosticoSalida], dependencies=[Depends(rol_operador)])
def listar_diagnosticos(episodio_id: int, db: Session = Depends(get_db)):
    return db.query(Diagnostico).filter(Diagnostico.episodio_id == episodio_id).order_by(Diagnostico.id.desc()).all()
