"""Tareas periódicas: colector (cada POLL_INTERVAL_SEC), inferencia + episodios
+ alertas (cada INFER_INTERVAL_MIN)."""
from __future__ import annotations

import logging

from apscheduler.schedulers.background import BackgroundScheduler

from app.config import get_settings
from app.db import SessionLocal
from app.ml.infer import inferir_todos
from app.services.alerts import emitir_alerta
from app.services.collector import recolectar_todos
from app.services.episodes import consolidar_desde_prediccion

logger = logging.getLogger("mlari.scheduler")

_scheduler: BackgroundScheduler | None = None


def _job_colector() -> None:
    db = SessionLocal()
    try:
        resultados = recolectar_todos(db)
        logger.info("colector: %d elementos procesados", len(resultados))
    except Exception:
        logger.exception("colector: fallo en el ciclo periódico")
    finally:
        db.close()


def _job_inferencia() -> None:
    db = SessionLocal()
    try:
        predicciones = inferir_todos(db)
        for pred in predicciones:
            episodio = consolidar_desde_prediccion(db, pred)
            if episodio:
                emitir_alerta(db, episodio, detector="ml", horizonte_min=pred.horizonte_min)
        logger.info("inferencia: %d predicciones procesadas", len(predicciones))
    except Exception:
        logger.exception("inferencia: fallo en el ciclo periódico (¿hay un modelo activo?)")
    finally:
        db.close()


def iniciar_scheduler() -> BackgroundScheduler:
    global _scheduler
    settings = get_settings()
    if _scheduler is not None:
        return _scheduler
    _scheduler = BackgroundScheduler(timezone=settings.tz)
    _scheduler.add_job(_job_colector, "interval", seconds=settings.poll_interval_sec, id="colector", max_instances=1)
    _scheduler.add_job(_job_inferencia, "interval", minutes=settings.infer_interval_min, id="inferencia", max_instances=1)
    _scheduler.start()
    return _scheduler


def detener_scheduler() -> None:
    global _scheduler
    if _scheduler is not None:
        _scheduler.shutdown(wait=False)
        _scheduler = None
