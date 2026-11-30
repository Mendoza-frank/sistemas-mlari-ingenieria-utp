"""Prueba de integración del motor con el gemelo SSH/SNMP de R7."""
from __future__ import annotations

import datetime as dt
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "mlari-core"))

from app.db import SessionLocal
from app.models.diagnostico import Diagnostico
from app.models.episodios import Episodio
from app.models.inventario import Elemento
from app.models.recuperacion import CatalogoAccion, Respaldo, Verificacion
from app.recovery.decision_engine import decidir
from lab.simuladores.estado import actualizar_elemento, cargar


def main() -> None:
    db = SessionLocal()
    try:
        elemento = db.query(Elemento).filter_by(codigo="R7", modo="simulado").one()
        accion = db.query(CatalogoAccion).filter_by(codigo="IFACE_NO_SHUT_ROUTER").one()
        actualizar_elemento("R7", {"interfaz_admin_up": False, "interfaz_oper_up": False})
        episodio = Episodio(elemento_id=elemento.id, inicio=dt.datetime.now(), estado="diagnosticado", severidad="media", resumen="Prueba de integración SSH simulada")
        db.add(episodio)
        db.flush()
        db.add(Diagnostico(episodio_id=episodio.id, proveedor="prueba_integracion", modelo_llm="sin_llm", hechos=["interfaz down"], hipotesis=[], limitaciones=[], accion_recomendada_id=accion.id, confianza=1.0, respuesta_cruda="Prueba de integración, sin inferencia LLM", ts=dt.datetime.now()))
        db.commit()
        ok, mensaje, intervencion = decidir(db, episodio.id, "GigabitEthernet0/0", usuario="integracion", rol="administrador")
        respaldos = db.query(Respaldo).filter_by(intervencion_id=intervencion.id).count() if intervencion else 0
        verificaciones = db.query(Verificacion).filter_by(intervencion_id=intervencion.id).count() if intervencion else 0
        interfaz_up = cargar()["R7"]["interfaz_oper_up"]
        print(f"episodio={episodio.id} intervencion={intervencion.id if intervencion else None} estado={intervencion.estado if intervencion else None} respaldos={respaldos} verificaciones={verificaciones} interfaz_up={interfaz_up} mensaje={mensaje}")
        assert ok and intervencion.estado == "exitosa" and respaldos == 1 and verificaciones >= 2 and interfaz_up
    finally:
        actualizar_elemento("R7", {"interfaz_admin_up": True, "interfaz_oper_up": True})
        db.close()


if __name__ == "__main__":
    main()
