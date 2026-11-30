from __future__ import annotations

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.routers import (
    acciones, alertas, asistente, auditoria, calidad, configuracion, diagnostico, elementos,
    episodios, exportacion, incidentes, intervenciones, laboratorio, mediciones, modelo, predicciones,
)
from app.scheduler import detener_scheduler, iniciar_scheduler

logging.basicConfig(level=logging.INFO)


@asynccontextmanager
async def lifespan(app: FastAPI):
    iniciar_scheduler()
    yield
    detener_scheduler()


app = FastAPI(
    title="MLARI Core",
    description="Servicios de monitoreo, ML, diagnóstico y recuperación de MLARI (Cable Milenio S.A.C.)",
    version="0.2.0",
    lifespan=lifespan,
)


@app.get("/health", tags=["sistema"])
def health() -> dict:
    return {"status": "ok"}


for router in (
    elementos.router, mediciones.router, calidad.router, modelo.router, predicciones.router,
    alertas.router, episodios.router, diagnostico.router, acciones.router, intervenciones.router,
    incidentes.router, auditoria.router, exportacion.router, laboratorio.router, configuracion.router,
    asistente.router,
):
    app.include_router(router)
