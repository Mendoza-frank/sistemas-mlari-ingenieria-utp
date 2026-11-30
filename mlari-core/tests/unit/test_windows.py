import datetime as dt

from app.config import get_settings
from app.models.series import Medicion
from app.services.windows import construir_ventana


def _insertar_mediciones(db, elemento_id, inicio, cantidad, paso_segundos):
    for i in range(cantidad):
        db.add(
            Medicion(
                elemento_id=elemento_id,
                ts=inicio + dt.timedelta(seconds=i * paso_segundos),
                latencia_ms=10.0,
                perdida_pct=0.0,
                fuente="icmp",
                origen="SINTETICO",
            )
        )
    db.flush()


def test_ventana_incompleta_se_rechaza(db, elemento_prueba):
    settings = get_settings()
    inicio = dt.datetime(2026, 1, 1, 0, 0, 0)
    fin = inicio + dt.timedelta(minutes=10)
    esperadas = (fin - inicio).total_seconds() / settings.poll_interval_sec

    _insertar_mediciones(db, elemento_prueba.id, inicio, cantidad=max(1, int(esperadas * 0.2)), paso_segundos=settings.poll_interval_sec)

    ventana = construir_ventana(db, elemento_prueba.id, inicio, fin)

    assert ventana.apta is False
    assert ventana.motivo_rechazo is not None
    assert ventana.completitud_pct < settings.window_min_completeness_pct


def test_ventana_completa_se_acepta(db, elemento_prueba):
    settings = get_settings()
    inicio = dt.datetime(2026, 1, 1, 0, 0, 0)
    fin = inicio + dt.timedelta(minutes=10)
    esperadas = int((fin - inicio).total_seconds() / settings.poll_interval_sec)

    _insertar_mediciones(db, elemento_prueba.id, inicio, cantidad=esperadas, paso_segundos=settings.poll_interval_sec)

    ventana = construir_ventana(db, elemento_prueba.id, inicio, fin)

    assert ventana.apta is True
    assert ventana.motivo_rechazo is None
    assert ventana.completitud_pct >= settings.window_min_completeness_pct
