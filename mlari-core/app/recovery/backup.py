from __future__ import annotations

import datetime as dt
import hashlib

from sqlalchemy.orm import Session

from app.models.inventario import Elemento
from app.models.recuperacion import Respaldo
from app.recovery.ssh_client import obtener_configuracion


def respaldar(db: Session, intervencion_id: int, elemento: Elemento) -> Respaldo:
    contenido = obtener_configuracion(elemento)
    valido = bool(contenido.strip()) and not contenido.startswith("ERROR_CONEXION:")
    if not valido:
        raise RuntimeError("No se pudo obtener una configuración válida por SSH")
    hash_contenido = hashlib.sha256(contenido.encode("utf-8", errors="replace")).hexdigest()
    respaldo = Respaldo(
        intervencion_id=intervencion_id, elemento_id=elemento.id,
        contenido=contenido, hash=hash_contenido, ts=dt.datetime.now(),
    )
    db.add(respaldo)
    db.commit()
    db.refresh(respaldo)
    return respaldo
