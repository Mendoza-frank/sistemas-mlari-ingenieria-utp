"""Crea el esquema y carga las semillas ejecutando db/schema.sql, seed_elementos.sql
y seed_catalogo.sql contra la base configurada en .env (idempotente: usa
CREATE TABLE IF NOT EXISTS / ON DUPLICATE KEY UPDATE)."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from sqlalchemy import text

from app.db import engine

ROOT = Path(__file__).resolve().parents[2]
ARCHIVOS = ["db/schema.sql", "db/seed_elementos.sql", "db/seed_catalogo.sql"]


def main() -> None:
    with engine.begin() as conn:
        for nombre in ARCHIVOS:
            sql = (ROOT / nombre).read_text(encoding="utf-8")
            for statement in [s.strip() for s in sql.split(";") if s.strip() and not s.strip().startswith("--")]:
                conn.execute(text(statement))
            print(f"[init_db] aplicado {nombre}")


if __name__ == "__main__":
    main()
