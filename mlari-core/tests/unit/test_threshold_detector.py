from app.ml.threshold_detector import evaluar, registrar
from app.models.ml import DetectorUmbral


def test_detector_umbral_resultados_separados_del_ml(db, elemento_prueba):
    fila = {"latencia_ms": 200, "perdida_pct": 5, "cpu_pct": 10}
    resultado = evaluar(fila)
    assert resultado["latencia_alta"] is True
    assert resultado["perdida_alta"] is False

    filas = registrar(db, elemento_prueba.id, __import__("datetime").datetime.now(), fila)
    assert all(isinstance(f, DetectorUmbral) for f in filas)
    assert db.query(DetectorUmbral).filter(DetectorUmbral.elemento_id == elemento_prueba.id).count() == len(filas)
