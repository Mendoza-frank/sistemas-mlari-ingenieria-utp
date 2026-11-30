from __future__ import annotations

from sqlalchemy.orm import Session

from app.models.recuperacion import CatalogoAccion


def buscar_accion(db: Session, codigo: str) -> CatalogoAccion | None:
    return db.query(CatalogoAccion).filter(CatalogoAccion.codigo == codigo).first()


def listar_por_tipo(db: Session, tipo_equipo: str) -> list[CatalogoAccion]:
    return db.query(CatalogoAccion).filter(CatalogoAccion.tipo_equipo == tipo_equipo).all()
