"""Exportación CSV/Excel (CU-18). Siempre lee directo de la BD, nunca inventa filas."""
from __future__ import annotations

import csv
import datetime as dt
import io

from openpyxl import Workbook
from sqlalchemy.orm import Session

from app.models.episodios import Alerta, Episodio, Incidente
from app.models.ml import Prediccion
from app.models.recuperacion import Intervencion
from app.models.series import Medicion

TABLAS = {
    "mediciones": (Medicion, "ts"),
    "predicciones": (Prediccion, "ts"),
    "alertas": (Alerta, "ts_emision"),
    "episodios": (Episodio, "inicio"),
    "incidentes": (Incidente, "inicio"),
    "intervenciones": (Intervencion, "creado_en"),
}


def _filas(db: Session, tipo: str, desde: dt.datetime, hasta: dt.datetime) -> tuple[list[str], list[list]]:
    if tipo not in TABLAS:
        raise ValueError(f"tipo de exportación no soportado: {tipo}")
    modelo, campo_fecha = TABLAS[tipo]
    columna = getattr(modelo, campo_fecha)
    registros = db.query(modelo).filter(columna.between(desde, hasta)).order_by(columna).all()
    columnas = [c.name for c in modelo.__table__.columns]
    filas = [[getattr(r, c) for c in columnas] for r in registros]
    return columnas, filas


def exportar_csv(db: Session, tipo: str, desde: dt.datetime, hasta: dt.datetime) -> str:
    columnas, filas = _filas(db, tipo, desde, hasta)
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(columnas)
    writer.writerows(filas)
    return buf.getvalue()


def exportar_xlsx(db: Session, tipo: str, desde: dt.datetime, hasta: dt.datetime) -> bytes:
    columnas, filas = _filas(db, tipo, desde, hasta)
    wb = Workbook()
    ws = wb.active
    ws.title = tipo[:31]
    ws.append(columnas)
    for fila in filas:
        ws.append([str(v) if isinstance(v, (dict, list)) else v for v in fila])
    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()
