import csv
import datetime as dt
import io
from openpyxl import load_workbook

from app.models.series import Medicion
from app.services.export import exportar_csv, exportar_xlsx


def test_exportacion_csv_coincide_con_la_bd(db, elemento_prueba):
    ts = dt.datetime.now()
    medicion = Medicion(elemento_id=elemento_prueba.id, ts=ts, latencia_ms=5.0, perdida_pct=0.0, fuente="icmp", origen="SINTETICO")
    db.add(medicion)
    db.flush()

    csv_texto = exportar_csv(db, "mediciones", ts - dt.timedelta(minutes=1), ts + dt.timedelta(minutes=1))
    filas = list(csv.reader(io.StringIO(csv_texto)))

    assert filas[0][0] == "id"
    datos = [f for f in filas[1:] if f]
    assert any(int(f[0]) == medicion.id for f in datos)


def test_exportacion_xlsx_coincide_con_csv(db, elemento_prueba):
    ts = dt.datetime.now()
    db.add(Medicion(elemento_id=elemento_prueba.id, ts=ts, latencia_ms=7.0, perdida_pct=0.0, fuente="icmp", origen="SINTETICO"))
    db.flush()
    desde, hasta = ts - dt.timedelta(minutes=1), ts + dt.timedelta(minutes=1)
    csv_rows = list(csv.reader(io.StringIO(exportar_csv(db, "mediciones", desde, hasta))))
    workbook = load_workbook(io.BytesIO(exportar_xlsx(db, "mediciones", desde, hasta)), read_only=True)
    xlsx_rows = list(workbook.active.values)
    assert csv_rows[0] == list(xlsx_rows[0])
    assert {int(row[0]) for row in csv_rows[1:] if row} == {row[0] for row in xlsx_rows[1:]}
