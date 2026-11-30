"""Escalamiento, atención del técnico y cierre de episodios."""
from __future__ import annotations

import datetime as dt

from sqlalchemy.orm import Session

from app.models.atencion import Atencion, Cierre
from app.models.episodios import Episodio


def escalar(db: Session, episodio_id: int, motivo: str, usuario: str) -> Episodio:
    episodio = db.get(Episodio, episodio_id)
    if not episodio:
        raise ValueError("Episodio no encontrado")
    episodio.estado = "escalado"
    episodio.resumen = f"{episodio.resumen or ''} | Escalado: {motivo}".strip(" |")
    db.commit()
    db.refresh(episodio)
    return episodio


def registrar_atencion(db: Session, episodio_id: int, tecnico: str, nota: str, acciones_manuales: str | None) -> Atencion:
    episodio = db.get(Episodio, episodio_id)
    if not episodio:
        raise ValueError("Episodio no encontrado")
    atencion = Atencion(
        episodio_id=episodio_id, tecnico=tecnico, nota=nota,
        acciones_manuales=acciones_manuales, ts=dt.datetime.now(),
    )
    db.add(atencion)
    episodio.estado = "en_atencion"
    db.commit()
    db.refresh(atencion)
    return atencion


def cerrar(db: Session, episodio_id: int, usuario: str, causa: str, resolucion: str, evidencias: list[str]) -> Cierre:
    if not causa or not evidencias:
        raise ValueError("No se puede cerrar un episodio sin causa y evidencia")
    episodio = db.get(Episodio, episodio_id)
    if not episodio:
        raise ValueError("Episodio no encontrado")
    if db.query(Cierre).filter(Cierre.episodio_id == episodio_id).first():
        raise ValueError("El episodio ya tiene un cierre registrado")

    cierre = Cierre(
        episodio_id=episodio_id, usuario=usuario, causa=causa,
        resolucion=resolucion, evidencias=evidencias, ts=dt.datetime.now(),
    )
    db.add(cierre)
    episodio.estado = "cerrado"
    episodio.fin = dt.datetime.now()
    db.commit()
    db.refresh(cierre)
    return cierre
