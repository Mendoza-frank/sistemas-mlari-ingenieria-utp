"""Importa registros autorizados (p. ej. exportados de PRTG o Cacti) a
mediciones, con origen='REAL'. Formato esperado de columnas del CSV:
codigo_elemento, ts, latencia_ms, perdida_pct, jitter_ms, cpu_pct, trafico_in_bps, trafico_out_bps
"""
from __future__ import annotations

import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.db import SessionLocal
from app.models.inventario import Elemento
from app.models.series import Medicion


def importar(ruta_csv: str) -> int:
    db = SessionLocal()
    total = 0
    try:
        elementos = {e.codigo: e.id for e in db.query(Elemento).all()}
        with open(ruta_csv, newline="", encoding="utf-8") as f:
            for fila in csv.DictReader(f):
                elemento_id = elementos.get(fila["codigo_elemento"])
                if not elemento_id:
                    print(f"[import_csv] elemento no encontrado, se omite: {fila['codigo_elemento']}")
                    continue
                db.add(Medicion(
                    elemento_id=elemento_id, ts=fila["ts"],
                    latencia_ms=fila.get("latencia_ms") or None, perdida_pct=fila.get("perdida_pct") or None,
                    jitter_ms=fila.get("jitter_ms") or None, cpu_pct=fila.get("cpu_pct") or None,
                    trafico_in_bps=fila.get("trafico_in_bps") or None, trafico_out_bps=fila.get("trafico_out_bps") or None,
                    fuente="csv", origen="REAL",
                ))
                total += 1
        db.commit()
    finally:
        db.close()
    return total


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Uso: python import_csv.py ruta/al/archivo.csv")
        sys.exit(1)
    print(f"[import_csv] {importar(sys.argv[1])} registros importados con origen=REAL")
