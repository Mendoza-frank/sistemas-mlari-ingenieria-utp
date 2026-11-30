from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.config import get_settings
from app.db import get_db
from app.models.sistema import Configuracion
from app.schemas.sistema import ConfiguracionActualizar, ConfiguracionItem
from app.security import rol_administrador, rol_operador

router = APIRouter(prefix="/configuracion", tags=["configuracion"])


@router.get("", response_model=list[ConfiguracionItem], dependencies=[Depends(rol_operador)])
def listar(db: Session = Depends(get_db)):
    settings = get_settings()
    efectivos = [
        ConfiguracionItem(clave="horizon_min", valor=str(settings.horizon_min)),
        ConfiguracionItem(clave="confidence_threshold", valor=str(settings.confidence_threshold)),
        ConfiguracionItem(clave="window_min", valor=str(settings.window_min)),
        ConfiguracionItem(clave="llm_provider", valor=settings.llm_provider),
        ConfiguracionItem(clave="poll_interval_sec", valor=str(settings.poll_interval_sec)),
        ConfiguracionItem(clave="infer_interval_min", valor=str(settings.infer_interval_min)),
    ]
    guardados = {c.clave: c.valor for c in db.query(Configuracion).all()}
    for item in efectivos:
        if item.clave in guardados:
            item.valor = guardados[item.clave]
    return efectivos


@router.put("", response_model=ConfiguracionItem, dependencies=[Depends(rol_administrador)])
def actualizar(datos: ConfiguracionActualizar, db: Session = Depends(get_db)):
    fila = db.query(Configuracion).filter(Configuracion.clave == datos.clave).first()
    if fila:
        fila.valor = datos.valor
    else:
        fila = Configuracion(clave=datos.clave, valor=datos.valor)
        db.add(fila)
    db.commit()
    db.refresh(fila)
    return ConfiguracionItem(clave=fila.clave, valor=fila.valor)
