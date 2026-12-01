"""Inyección de fallas con fase de degradación previa. En equipos reales de
EVE-NG la falla se inyectaría por SSH (p. ej. shutdown de una interfaz); en
simulados, escribe directamente en lab/estado_simulado.json, que
snmp_agent_sim.py interpola gradualmente hacia el objetivo de falla.
"""
from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from lab.simuladores import estado as estado_mod  # noqa: E402

OBJETIVOS_FALLA = {
    "latencia": {"latencia_ms": 400, "jitter_ms": 40},
    "perdida": {"perdida_pct": 70},
    "cpu": {"cpu_pct": 97},
    "interfaz_caida": {"latencia_ms": None, "perdida_pct": 100},
    # Falla física (p. ej. cable cortado): un "no shutdown" no la corrige.
    "falla_fisica": {"latencia_ms": None, "perdida_pct": 100},
}


def inyectar(codigo: str, tipo_falla: str, duracion_min: int, degradacion_min: int) -> None:
    objetivo = OBJETIVOS_FALLA.get(tipo_falla)
    if objetivo is None:
        raise ValueError(f"tipo de falla no reconocido: {tipo_falla}")

    cambios: dict = {"falla_activa": {
        "inicio_ts": time.time(), "duracion_s": degradacion_min * 60, "objetivo": objetivo, "auto_resolver": False,
    }}
    if tipo_falla in ("interfaz_caida", "falla_fisica"):
        cambios["interfaz_admin_up"] = False
        cambios["interfaz_oper_up"] = False
    cambios["falla_fisica"] = tipo_falla == "falla_fisica"
    estado_mod.actualizar_elemento(codigo, cambios)
    print(f"[fault_injector] falla '{tipo_falla}' inyectada en {codigo}: fase previa {degradacion_min} min, luego degradado {duracion_min} min")


def restaurar(codigo: str) -> None:
    estado_mod.actualizar_elemento(codigo, {"falla_activa": None, "falla_fisica": False, "interfaz_admin_up": True, "interfaz_oper_up": True})
    print(f"[fault_injector] {codigo} restaurado a baseline")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("codigo")
    sub = parser.add_subparsers(dest="accion", required=True)
    p_iny = sub.add_parser("inyectar")
    p_iny.add_argument("tipo", choices=list(OBJETIVOS_FALLA.keys()))
    p_iny.add_argument("--duracion-min", type=int, default=10)
    p_iny.add_argument("--degradacion-min", type=int, default=5)
    sub.add_parser("restaurar")
    args = parser.parse_args()

    if args.accion == "inyectar":
        inyectar(args.codigo, args.tipo, args.duracion_min, args.degradacion_min)
    else:
        restaurar(args.codigo)
