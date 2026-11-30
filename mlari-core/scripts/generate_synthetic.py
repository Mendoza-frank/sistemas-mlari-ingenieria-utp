"""Genera 180 días por hora (43200 registros) para los 10 elementos, con
incidentes que tienen una fase de degradación previa de varios minutos/horas.
origen='SINTETICO' en todas las filas, para no mezclarse con datos reales.
"""
from __future__ import annotations

import datetime as dt
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.db import SessionLocal
from app.models.inventario import Elemento
from app.models.series import Medicion

DIAS = 180
HORAS = DIAS * 24

BASE_POR_TIPO = {
    "router": {"latencia_ms": 8, "perdida_pct": 0, "jitter_ms": 0.8, "cpu_pct": 15, "trafico_in_bps": 3_000_000, "trafico_out_bps": 1_200_000},
    "switch": {"latencia_ms": 3, "perdida_pct": 0, "jitter_ms": 0.4, "cpu_pct": 8, "trafico_in_bps": 1_000_000, "trafico_out_bps": 900_000},
    "mikrotik": {"latencia_ms": 4, "perdida_pct": 0, "jitter_ms": 0.5, "cpu_pct": 18, "trafico_in_bps": 400_000, "trafico_out_bps": 380_000},
    "enlace_wan": {"latencia_ms": 15, "perdida_pct": 0, "jitter_ms": 1.5, "cpu_pct": None, "trafico_in_bps": 5_000_000, "trafico_out_bps": 2_000_000},
}


def generar_para_elemento(elemento: Elemento, inicio: dt.datetime, rng: random.Random) -> list[Medicion]:
    base = BASE_POR_TIPO[elemento.tipo]
    filas: list[Medicion] = []

    n_incidentes = rng.randint(15, 25)
    inicios_incidente = sorted(rng.sample(range(24, HORAS - 24), n_incidentes))
    duracion_incidente = {h: rng.randint(1, 4) for h in inicios_incidente}
    duracion_degradacion = {h: rng.randint(2, 6) for h in inicios_incidente}

    for i in range(HORAS):
        ts = inicio + dt.timedelta(hours=i)
        factor = 1.0
        en_incidente = False
        for h in inicios_incidente:
            pre = h - duracion_degradacion[h]
            if pre <= i < h:
                progreso = (i - pre) / max(1, duracion_degradacion[h])
                factor = max(factor, 1 + progreso * 4)
            elif h <= i < h + duracion_incidente[h]:
                en_incidente = True

        ruido = 1 + rng.uniform(-0.1, 0.1)
        if en_incidente:
            perdida = 100.0
            latencia = None
            cpu = base["cpu_pct"] * 3 if base["cpu_pct"] else None
        else:
            perdida = min(100.0, base["perdida_pct"] + max(0, (factor - 1) * 15))
            latencia = base["latencia_ms"] * factor * ruido if base["latencia_ms"] else None
            cpu = min(100.0, base["cpu_pct"] * factor * ruido) if base["cpu_pct"] else None

        filas.append(
            Medicion(
                elemento_id=elemento.id,
                ts=ts,
                latencia_ms=latencia,
                perdida_pct=perdida,
                jitter_ms=(base["jitter_ms"] * factor * ruido) if base["jitter_ms"] else None,
                trafico_in_bps=int(base["trafico_in_bps"] * ruido) if base["trafico_in_bps"] else None,
                trafico_out_bps=int(base["trafico_out_bps"] * ruido) if base["trafico_out_bps"] else None,
                cpu_pct=cpu,
                disponibilidad=0.0 if en_incidente else max(0.0, 100 - perdida),
                fuente="csv",
                origen="SINTETICO",
            )
        )
    return filas


def main() -> None:
    db = SessionLocal()
    rng = random.Random(1234)
    inicio = dt.datetime.now() - dt.timedelta(days=DIAS)
    elementos = db.query(Elemento).all()
    total = 0
    try:
        for elemento in elementos:
            filas = generar_para_elemento(elemento, inicio, rng)
            db.bulk_save_objects(filas)
            total += len(filas)
            print(f"[generate_synthetic] {elemento.codigo}: {len(filas)} registros")
        db.commit()
        print(f"[generate_synthetic] total insertado: {total}")
    finally:
        db.close()


if __name__ == "__main__":
    main()
