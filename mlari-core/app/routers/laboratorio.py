from __future__ import annotations

import subprocess
import sys
from pathlib import Path

from fastapi import APIRouter, Depends

from app.security import rol_administrador, rol_operador

router = APIRouter(prefix="/lab", tags=["laboratorio"])
LAB_VERIFICAR = Path(__file__).resolve().parents[3] / "lab" / "verificar.py"


@router.get("/verificar", dependencies=[Depends(rol_operador)])
def verificar():
    resultado = subprocess.run([sys.executable, str(LAB_VERIFICAR), "--json"], capture_output=True, text=True, timeout=60)
    return {"salida_cruda": resultado.stdout, "codigo": resultado.returncode}


@router.post("/inyectar", dependencies=[Depends(rol_administrador)])
def inyectar(codigo: str, duracion_min: int = 10, degradacion_min: int = 5):
    from lab.simuladores import estado as estado_mod
    import time

    estado_mod.actualizar_elemento(codigo, {
        "falla_activa": {
            "inicio_ts": time.time(), "duracion_s": degradacion_min * 60,
            "objetivo": {"latencia_ms": 400, "perdida_pct": 60, "cpu_pct": 95},
            "auto_resolver": False,
        }
    })
    return {"status": "falla inyectada", "codigo": codigo}


@router.post("/restaurar", dependencies=[Depends(rol_administrador)])
def restaurar(codigo: str):
    from lab.simuladores import estado as estado_mod

    estado_mod.actualizar_elemento(codigo, {"falla_activa": None})
    return {"status": "restaurado", "codigo": codigo}
