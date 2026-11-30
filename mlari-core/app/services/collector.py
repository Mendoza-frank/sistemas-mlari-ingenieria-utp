"""Colector SNMP + ICMP -> tabla mediciones (y fallos_adquisicion si falla).

Metodología de medición (documentada aquí porque es una decisión de diseño,
no solo implementación): la latencia/pérdida/jitter se miden con ICMP real
(`ping`, un paquete a la vez, cronometrado desde Python) porque es portable
entre Windows y Linux sin depender del formato de salida localizado de
`ping.exe`. El tráfico y CPU se leen por SNMP sobre un sub-árbol propio del
laboratorio (no es un MIB de fabricante real, porque los equipos de este
laboratorio son simulados o no exponen SNMP real todavía — ver
docs/AUDITORIA.md): 1.3.6.1.4.1.55850.{1=cpu_pct*100, 2=trafico_in_bps,
3=trafico_out_bps}. El simulador en lab/simuladores/snmp_agent_sim.py expone
exactamente ese sub-árbol.
"""
from __future__ import annotations

import datetime as dt
import platform
import statistics
import subprocess
import time
from dataclasses import dataclass

from sqlalchemy.orm import Session

from app.config import get_settings
from app.models.inventario import Elemento
from app.models.series import FalloAdquisicion, Medicion

OID_CPU = "1.3.6.1.4.1.55850.1.0"
OID_IN = "1.3.6.1.4.1.55850.2.0"
OID_OUT = "1.3.6.1.4.1.55850.3.0"


@dataclass
class MuestraIcmp:
    latencia_ms: float | None
    perdida_pct: float
    jitter_ms: float | None


def _ping_una_vez(host: str, timeout_s: float) -> float | None:
    try:
        if platform.system() == "Windows":
            cmd = ["ping", "-n", "1", "-w", str(int(timeout_s * 1000)), host]
        else:
            cmd = ["ping", "-c", "1", "-W", str(int(timeout_s)), host]
        inicio = time.perf_counter()
        result = subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=timeout_s + 1)
        elapsed_ms = (time.perf_counter() - inicio) * 1000
        return elapsed_ms if result.returncode == 0 else None
    except Exception:
        return None


def medir_icmp(host: str, muestras: int = 5, timeout_s: float = 1.0) -> MuestraIcmp:
    tiempos = [t for t in (_ping_una_vez(host, timeout_s) for _ in range(muestras)) if t is not None]
    perdidos = muestras - len(tiempos)
    perdida_pct = round((perdidos / muestras) * 100, 2)
    if not tiempos:
        return MuestraIcmp(None, perdida_pct, None)
    latencia_ms = round(statistics.mean(tiempos), 3)
    jitter_ms = round(statistics.pstdev(tiempos), 3) if len(tiempos) > 1 else 0.0
    return MuestraIcmp(latencia_ms, perdida_pct, jitter_ms)


def medir_snmp(host: str, port: int, community: str, timeout_s: float = 1.5) -> dict | None:
    try:
        from pysnmp.hlapi import (
            CommunityData,
            ContextData,
            ObjectIdentity,
            ObjectType,
            SnmpEngine,
            UdpTransportTarget,
            getCmd,
        )

        iterator = getCmd(
            SnmpEngine(),
            CommunityData(community, mpModel=1),
            UdpTransportTarget((host, port), timeout=timeout_s, retries=0),
            ContextData(),
            ObjectType(ObjectIdentity(OID_CPU)),
            ObjectType(ObjectIdentity(OID_IN)),
            ObjectType(ObjectIdentity(OID_OUT)),
        )
        error_indication, error_status, _, var_binds = next(iterator)
        if error_indication or error_status or len(var_binds) < 3:
            return None
        cpu_raw, in_raw, out_raw = (int(vb[1]) for vb in var_binds)
        return {"cpu_pct": cpu_raw / 100.0, "trafico_in_bps": in_raw, "trafico_out_bps": out_raw}
    except Exception:
        return None


def _destino(elemento: Elemento, settings) -> tuple[str, int, str]:
    """Decide a qué host/puerto/community apuntar: real si está `real_lab`, simulado si no."""
    if elemento.modo == "real_lab" and elemento.ip:
        return elemento.ip, settings.snmp_port, settings.snmp_community
    sim_port = settings.sim_snmp_port_base + elemento.id
    return settings.sim_snmp_host, sim_port, settings.sim_snmp_community


def recolectar_elemento(db: Session, elemento: Elemento) -> Medicion | FalloAdquisicion:
    settings = get_settings()
    ts = dt.datetime.now()
    host_icmp = elemento.ip if (elemento.modo == "real_lab" and elemento.ip) else settings.sim_snmp_host
    icmp = medir_icmp(host_icmp) if host_icmp else MuestraIcmp(None, 100.0, None)

    snmp_host, snmp_port, community = _destino(elemento, settings)
    snmp = medir_snmp(snmp_host, snmp_port, community)

    if icmp.latencia_ms is None and snmp is None:
        fallo = FalloAdquisicion(
            elemento_id=elemento.id,
            ts=ts,
            fuente="icmp",
            error=f"sin respuesta ICMP ni SNMP de {host_icmp}:{snmp_port}",
        )
        db.add(fallo)
        db.commit()
        db.refresh(fallo)
        return fallo

    medicion = Medicion(
        elemento_id=elemento.id,
        ts=ts,
        latencia_ms=icmp.latencia_ms,
        perdida_pct=icmp.perdida_pct,
        jitter_ms=icmp.jitter_ms,
        trafico_in_bps=(snmp or {}).get("trafico_in_bps"),
        trafico_out_bps=(snmp or {}).get("trafico_out_bps"),
        cpu_pct=(snmp or {}).get("cpu_pct"),
        disponibilidad=100.0 - icmp.perdida_pct if icmp.latencia_ms is not None else 0.0,
        fuente="snmp" if snmp else "icmp",
        origen=elemento.origen,
    )
    db.add(medicion)
    db.commit()
    db.refresh(medicion)
    return medicion


def recolectar_todos(db: Session) -> list[Medicion | FalloAdquisicion]:
    elementos = db.query(Elemento).filter(Elemento.activo.is_(True), Elemento.tipo != "enlace_wan").all()
    return [recolectar_elemento(db, e) for e in elementos]
