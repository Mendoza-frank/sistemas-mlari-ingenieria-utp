"""Motor de decisión: diagnóstico -> validación -> respaldo -> SSH -> verificación -> reversión si falla."""
from __future__ import annotations

import datetime as dt
import hashlib
import uuid

from sqlalchemy.orm import Session

from app.config import get_settings
from app.models.diagnostico import Diagnostico
from app.models.episodios import Episodio
from app.models.inventario import Elemento
from app.models.recuperacion import CatalogoAccion, Intervencion
from app.recovery.backup import respaldar
from app.recovery.catalog import buscar_accion
from app.recovery.locks import hay_intervencion_en_curso
from app.recovery.rollback import revertir
from app.recovery.ssh_client import ejecutar_comandos
from app.recovery.verify import verificar
from app.services.audit import registrar as auditar


def decidir(db: Session, episodio_id: int, interfaz: str | None, usuario: str = "motor", rol: str = "motor") -> tuple[bool, str, Intervencion | None]:
    settings = get_settings()
    episodio = db.get(Episodio, episodio_id)
    if not episodio:
        return False, "episodio no encontrado", None

    diagnostico = (
        db.query(Diagnostico)
        .filter(Diagnostico.episodio_id == episodio_id)
        .order_by(Diagnostico.id.desc())
        .first()
    )
    if not diagnostico:
        return False, "no hay diagnóstico previo para este episodio", None

    elemento = db.get(Elemento, episodio.elemento_id)
    accion = db.get(CatalogoAccion, diagnostico.accion_recomendada_id) if diagnostico.accion_recomendada_id else None

    def _bloquear(motivo: str) -> tuple[bool, str, Intervencion | None]:
        intervencion = Intervencion(
            episodio_id=episodio_id, accion_id=accion.id if accion else 0, estado="bloqueada",
            idempotency_key=str(uuid.uuid4()), iniciado_por="motor", ts_inicio=dt.datetime.now(), ts_fin=dt.datetime.now(),
            salida=motivo,
        ) if accion else None
        if intervencion:
            db.add(intervencion)
            db.commit()
            db.refresh(intervencion)
        episodio.estado = "escalado"
        db.commit()
        auditar(db, usuario=usuario, rol=rol, accion="decidir_bloqueada", entidad="episodio", entidad_id=episodio_id, detalle={"motivo": motivo})
        return False, motivo, intervencion

    if not accion:
        return _bloquear("sin acción recomendada por el diagnóstico (o se recomendó escalar)")
    if not accion.autorizada:
        return _bloquear(f"acción {accion.codigo} no está autorizada en el catálogo")
    if accion.tipo_equipo not in (elemento.tipo, "generico"):
        return _bloquear(f"acción {accion.codigo} no es compatible con tipo de equipo {elemento.tipo}")
    if float(diagnostico.confianza) < settings.confidence_threshold:
        return _bloquear(f"confianza {diagnostico.confianza} por debajo del umbral {settings.confidence_threshold}")
    if hay_intervencion_en_curso(db, elemento.id):
        return _bloquear("ya hay una intervención en curso sobre este elemento")

    idempotency_key = hashlib.sha256(f"{episodio_id}:{accion.id}:{dt.date.today()}".encode()).hexdigest()
    existente = db.query(Intervencion).filter(Intervencion.idempotency_key == idempotency_key).first()
    if existente:
        return True, "intervención ya registrada hoy para este episodio/acción (idempotencia)", existente

    intervencion = Intervencion(
        episodio_id=episodio_id, accion_id=accion.id, estado="ejecutando", intento=1,
        idempotency_key=idempotency_key, iniciado_por="motor", ts_inicio=dt.datetime.now(),
    )
    db.add(intervencion)
    db.commit()
    db.refresh(intervencion)
    episodio.estado = "en_intervencion"
    db.commit()

    try:
        respaldo = respaldar(db, intervencion.id, elemento)
    except Exception as exc:
        intervencion.estado = "bloqueada"
        intervencion.salida = f"respaldo inválido: {exc}"
        intervencion.ts_fin = dt.datetime.now()
        episodio.estado = "escalado"
        db.commit()
        return False, "respaldo inválido", intervencion
    if respaldo.hash is None:
        intervencion.salida = "respaldo inválido, se bloquea la ejecución"
        db.commit()
        return False, "respaldo inválido", intervencion

    comandos = [c.format(interfaz=interfaz or "") for c in accion.plantilla_comandos]
    salida = ejecutar_comandos(elemento, comandos)
    intervencion.salida = salida
    if salida.startswith("ERROR_CONEXION:"):
        intervencion.estado = "indeterminada"
        intervencion.ts_fin = dt.datetime.now()
        episodio.estado = "escalado"
        db.commit()
        return False, salida, intervencion

    for intento in range(1, accion.max_reintentos + 1):
        intervencion.intento = intento
        verificaciones = verificar(db, intervencion.id, elemento, accion.verificacion)
        if all(v.resultado for v in verificaciones):
            intervencion.estado = "exitosa"
            intervencion.ts_fin = dt.datetime.now()
            episodio.estado = "verificado"
            db.commit()
            auditar(db, usuario=usuario, rol=rol, accion="intervencion_exitosa", entidad="intervencion", entidad_id=intervencion.id, detalle={})
            return True, "intervención exitosa y verificada", intervencion
        if intento < accion.max_reintentos:
            ejecutar_comandos(elemento, comandos)
            continue

    salida_rollback = revertir(elemento, accion, interfaz)
    intervencion.salida = f"{intervencion.salida}\n--ROLLBACK--\n{salida_rollback}"
    verificaciones_post = verificar(db, intervencion.id, elemento, accion.verificacion)
    intervencion.estado = "revertida" if any(v.resultado for v in verificaciones_post) else "indeterminada"
    intervencion.ts_fin = dt.datetime.now()
    episodio.estado = "escalado"
    db.commit()
    auditar(db, usuario=usuario, rol=rol, accion="intervencion_revertida", entidad="intervencion", entidad_id=intervencion.id, detalle={"estado": intervencion.estado})
    return False, f"la verificación falló tras {accion.max_reintentos} intentos; se revirtió ({intervencion.estado})", intervencion
