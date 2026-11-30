import csv
import datetime as dt
import io

from app.models.series import Medicion
from app.services.export import exportar_csv


def test_exportacion_csv_coincide_con_la_bd(db, elemento_prueba):
    ts = dt.datetime.now()
    db.add(Medicion(elemento_id=elemento_prueba.id, ts=ts, latencia_ms=5.0, perdida_pct=0.0, fuente="icmp", origen="SINTETICO"))
    db.flush()

    csv_texto = exportar_csv(db, "mediciones", ts - dt.timedelta(minutes=1), ts + dt.timedelta(minutes=1))
    filas = list(csv.reader(io.StringIO(csv_texto)))

    assert filas[0][0] == "id"
    datos = [f for f in filas[1:] if f]
    assert len(datos) == 1
