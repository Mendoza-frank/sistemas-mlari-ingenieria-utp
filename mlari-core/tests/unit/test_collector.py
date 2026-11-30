import datetime as dt

from app.models.series import FalloAdquisicion, Medicion
from app.services import collector


def test_recolectar_elemento_guarda_medicion_cuando_hay_respuesta(db, elemento_prueba, monkeypatch):
    monkeypatch.setattr(
        collector, "medir_icmp", lambda host, **kw: collector.MuestraIcmp(12.5, 0.0, 1.1)
    )
    monkeypatch.setattr(
        collector, "medir_snmp", lambda host, port, community, **kw: {
            "cpu_pct": 23.4, "trafico_in_bps": 1000, "trafico_out_bps": 2000
        },
    )

    resultado = collector.recolectar_elemento(db, elemento_prueba)

    assert isinstance(resultado, Medicion)
    assert float(resultado.latencia_ms) == 12.5
    assert float(resultado.cpu_pct) == 23.4
    assert resultado.fuente == "snmp"
    assert resultado.origen == elemento_prueba.origen

    guardada = db.query(Medicion).filter(Medicion.elemento_id == elemento_prueba.id).one()
    assert guardada.id == resultado.id


def test_recolectar_elemento_registra_fallo_cuando_no_hay_respuesta(db, elemento_prueba, monkeypatch):
    monkeypatch.setattr(collector, "medir_icmp", lambda host, **kw: collector.MuestraIcmp(None, 100.0, None))
    monkeypatch.setattr(collector, "medir_snmp", lambda host, port, community, **kw: None)

    resultado = collector.recolectar_elemento(db, elemento_prueba)

    assert isinstance(resultado, FalloAdquisicion)
    assert resultado.elemento_id == elemento_prueba.id

    fallos = db.query(FalloAdquisicion).filter(FalloAdquisicion.elemento_id == elemento_prueba.id).all()
    assert len(fallos) == 1
