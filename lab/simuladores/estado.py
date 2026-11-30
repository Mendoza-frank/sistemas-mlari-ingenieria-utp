"""Estado compartido de los gemelos simulados del laboratorio.

Un único archivo JSON (lab/estado_simulado.json) es la fuente de verdad que
leen/escriben snmp_agent_sim.py, ssh_device_sim.py y fault_injector.py. Se
usa un archivo en vez de memoria compartida entre procesos porque cada
simulador (SNMP, SSH) corre en su propio proceso y esto evita acoplar su
ciclo de vida.
"""
from __future__ import annotations

import json
import threading
from pathlib import Path

ESTADO_PATH = Path(__file__).resolve().parent.parent / "estado_simulado.json"
_lock = threading.RLock()

BASELINE = {
    "R7": {"cpu_pct": 14.0, "trafico_in_bps": 3_500_000, "trafico_out_bps": 1_200_000, "latencia_ms": 8.0, "perdida_pct": 0.0, "jitter_ms": 0.8},
    "R8": {"cpu_pct": 11.0, "trafico_in_bps": 2_800_000, "trafico_out_bps": 900_000, "latencia_ms": 9.5, "perdida_pct": 0.0, "jitter_ms": 1.0},
    "R13": {"cpu_pct": 9.0, "trafico_in_bps": 1_200_000, "trafico_out_bps": 1_100_000, "latencia_ms": 3.5, "perdida_pct": 0.0, "jitter_ms": 0.4},
    "R14": {"cpu_pct": 9.5, "trafico_in_bps": 1_150_000, "trafico_out_bps": 1_050_000, "latencia_ms": 3.4, "perdida_pct": 0.0, "jitter_ms": 0.4},
    "R1": {"cpu_pct": 6.0, "trafico_in_bps": 600_000, "trafico_out_bps": 550_000, "latencia_ms": 2.1, "perdida_pct": 0.0, "jitter_ms": 0.3},
    "R2": {"cpu_pct": 6.2, "trafico_in_bps": 620_000, "trafico_out_bps": 560_000, "latencia_ms": 2.2, "perdida_pct": 0.0, "jitter_ms": 0.3},
    "MT1": {"cpu_pct": 18.0, "trafico_in_bps": 400_000, "trafico_out_bps": 380_000, "latencia_ms": 4.0, "perdida_pct": 0.0, "jitter_ms": 0.5},
    "MT2": {"cpu_pct": 17.5, "trafico_in_bps": 410_000, "trafico_out_bps": 390_000, "latencia_ms": 4.1, "perdida_pct": 0.0, "jitter_ms": 0.5},
}


def inicializar() -> dict:
    with _lock:
        if ESTADO_PATH.exists():
            return cargar()
        estado = {
            codigo: {**valores, "interfaz_admin_up": True, "interfaz_oper_up": True, "falla_activa": None}
            for codigo, valores in BASELINE.items()
        }
        guardar(estado)
        return estado


def cargar() -> dict:
    with _lock:
        if not ESTADO_PATH.exists():
            return inicializar()
        with open(ESTADO_PATH, "r", encoding="utf-8") as f:
            return json.load(f)


def guardar(estado: dict) -> None:
    with _lock:
        with open(ESTADO_PATH, "w", encoding="utf-8") as f:
            json.dump(estado, f, ensure_ascii=False, indent=2)


def actualizar_elemento(codigo: str, cambios: dict) -> dict:
    estado = cargar()
    estado.setdefault(codigo, dict(BASELINE.get(codigo, {})))
    estado[codigo].update(cambios)
    guardar(estado)
    return estado[codigo]
