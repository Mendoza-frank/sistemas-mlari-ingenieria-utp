import datetime as dt

import pytest

from app.models.episodios import Episodio
from app.services.escalation import cerrar


def _episodio(db, elemento_id):
    e = Episodio(elemento_id=elemento_id, inicio=dt.datetime.now(), estado="en_atencion", severidad="alta")
    db.add(e)
    db.flush()
    return e


def test_no_se_puede_cerrar_sin_causa_ni_evidencia(db, elemento_prueba):
    episodio = _episodio(db, elemento_prueba.id)
    with pytest.raises(ValueError):
        cerrar(db, episodio.id, "tecnico1", causa="", resolucion="ok", evidencias=[])


def test_cierre_con_causa_y_evidencia_si_funciona(db, elemento_prueba):
    episodio = _episodio(db, elemento_prueba.id)
    cierre = cerrar(db, episodio.id, "tecnico1", causa="interfaz caída", resolucion="se rehabilitó", evidencias=["log1"])
    assert cierre.causa == "interfaz caída"
    assert episodio.estado == "cerrado"
