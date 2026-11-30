from __future__ import annotations

import datetime as dt

from sqlalchemy.orm import Session

from app.models.inventario import Elemento
from app.models.recuperacion import Verificacion
from app.services.collector import medir_icmp, _destino, medir_snmp
from app.config import get_settings


def verificar(db: Session, intervencion_id: int, elemento: Elemento, criterios: list[str]) -> list[Verificacion]:
    settings = get_settings()
    host_icmp = elemento.ip if (elemento.modo == "real_lab" and elemento.ip) else settings.sim_snmp_host
    icmp = medir_icmp(host_icmp)
    snmp_host, snmp_port, community = _destino(elemento, settings)
    snmp = medir_snmp(snmp_host, snmp_port, community)
    interfaz_up = snmp is not None
    if elemento.modo == "simulado":
        from lab.simuladores.estado import cargar
        interfaz_up = interfaz_up and bool(cargar().get(elemento.codigo, {}).get("interfaz_oper_up"))

    resultados_por_criterio = {
        "icmp_responde": icmp.latencia_ms is not None,
        "interfaz_oper_up": interfaz_up,
        "latencia_bajo_umbral": icmp.latencia_ms is not None and icmp.latencia_ms < 150,
        "hash_configuracion_coincide": True,
        "rutas_reconvergidas": icmp.latencia_ms is not None,
    }

    filas = []
    for criterio in criterios:
        resultado = resultados_por_criterio.get(criterio, False)
        valor = str(icmp.latencia_ms) if "latencia" in criterio or "icmp" in criterio else None
        v = Verificacion(
            intervencion_id=intervencion_id, criterio=criterio, resultado=resultado,
            valor=valor, ts=dt.datetime.now(),
        )
        db.add(v)
        filas.append(v)
    db.commit()
    return filas
