"""Evita dos intervenciones concurrentes sobre el mismo elemento."""
from __future__ import annotations

from sqlalchemy.orm import Session

from app.models.episodios import Episodio
from app.models.recuperacion import Intervencion


def hay_intervencion_en_curso(db: Session, elemento_id: int) -> bool:
    en_curso = (
        db.query(Intervencion)
        .join(Episodio, Episodio.id == Intervencion.episodio_id)
        .filter(Episodio.elemento_id == elemento_id, Intervencion.estado.in_(["pendiente", "ejecutando"]))
        .first()
    )
    return en_curso is not None
