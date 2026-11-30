import datetime as dt

from app.models.ml import Modelo, Prediccion
from app.services.alerts import emitir_alerta
from app.services.episodes import consolidar_desde_prediccion


def _modelo(db):
    m = Modelo(
        version="test-v1", algoritmo="xgboost", variables=["latencia_ms"], horizonte_min=30,
        umbral=0.5, parametros={}, metricas_validacion={}, metricas_reservado={},
        fecha_entrenamiento=dt.datetime.now(), datos_origen="SINTETICO", activo=True,
    )
    db.add(m)
    db.flush()
    return m


def test_predicciones_repetidas_se_agrupan_en_un_episodio(db, elemento_prueba):
    modelo = _modelo(db)
    p1 = Prediccion(elemento_id=elemento_prueba.id, modelo_id=modelo.id, ts=dt.datetime.now(), probabilidad=0.9, umbral=0.5, horizonte_min=30, positiva=True, valida=True)
    p2 = Prediccion(elemento_id=elemento_prueba.id, modelo_id=modelo.id, ts=dt.datetime.now() + dt.timedelta(minutes=5), probabilidad=0.8, umbral=0.5, horizonte_min=30, positiva=True, valida=True)
    db.add_all([p1, p2])
    db.flush()

    ep1 = consolidar_desde_prediccion(db, p1)
    ep2 = consolidar_desde_prediccion(db, p2)

    assert ep1.id == ep2.id  # misma falla en curso -> un solo episodio, no uno por predicción


def test_emitir_alerta_no_duplica_para_el_mismo_detector(db, elemento_prueba):
    modelo = _modelo(db)
    p = Prediccion(elemento_id=elemento_prueba.id, modelo_id=modelo.id, ts=dt.datetime.now(), probabilidad=0.9, umbral=0.5, horizonte_min=30, positiva=True, valida=True)
    db.add(p)
    db.flush()
    episodio = consolidar_desde_prediccion(db, p)

    a1 = emitir_alerta(db, episodio, "ml", 30)
    a2 = emitir_alerta(db, episodio, "ml", 30)
    assert a1.id == a2.id
