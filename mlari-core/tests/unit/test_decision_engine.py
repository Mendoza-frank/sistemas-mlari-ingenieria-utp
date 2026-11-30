import datetime as dt

from app.models.diagnostico import Diagnostico
from app.models.episodios import Episodio
from app.models.recuperacion import CatalogoAccion
from app.recovery.decision_engine import decidir


def _accion(db, autorizada, tipo="router"):
    a = CatalogoAccion(
        codigo=f"TEST-{autorizada}-{tipo}", nombre="test", tipo_equipo=tipo,
        plantilla_comandos=[], plantilla_reversion=[], precondiciones=[], verificacion=[],
        riesgo="bajo", autorizada=autorizada, max_reintentos=1,
    )
    db.add(a)
    db.flush()
    return a


def test_motor_bloquea_accion_no_autorizada(db, elemento_prueba):
    episodio = Episodio(elemento_id=elemento_prueba.id, inicio=dt.datetime.now(), estado="diagnosticado", severidad="alta")
    db.add(episodio)
    db.flush()
    accion = _accion(db, autorizada=False, tipo=elemento_prueba.tipo)
    diagnostico = Diagnostico(
        episodio_id=episodio.id, proveedor="test", modelo_llm="test", hechos=[], hipotesis=[], limitaciones=[],
        accion_recomendada_id=accion.id, confianza=0.9, respuesta_cruda="", ts=dt.datetime.now(),
    )
    db.add(diagnostico)
    db.flush()

    procede, motivo, intervencion = decidir(db, episodio.id, interfaz=None)

    assert procede is False
    assert "no está autorizada" in motivo
    assert episodio.estado == "escalado"
