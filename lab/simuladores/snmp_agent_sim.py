"""Agente SNMP v2c simulado: un socket UDP por elemento, en el puerto
sim_snmp_port_base + id (ver lab/inventario.yaml). Responde GET sobre:

  1.3.6.1.2.1.1.1.0                 sysDescr (texto fijo por tipo de equipo)
  1.3.6.1.4.1.55850.1.0              cpu_pct * 100 (entero)
  1.3.6.1.4.1.55850.2.0              trafico_in_bps (entero)
  1.3.6.1.4.1.55850.3.0              trafico_out_bps (entero)

Los valores se leen de lab/estado_simulado.json (ver estado.py), que un hilo
de fondo actualiza cada 5 s con una caminata aleatoria acotada alrededor del
baseline, salvo que haya una falla activa (ver fault_injector.py), en cuyo
caso interpola hacia los valores de falla según su curva de rampa.
"""
from __future__ import annotations

import asyncio
import random
import sys
import threading
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from pyasn1.codec.ber import decoder, encoder
from pysnmp.proto import api

from lab.simuladores import estado as estado_mod

SYS_DESCR_OID = "1.3.6.1.2.1.1.1.0"
OID_CPU = "1.3.6.1.4.1.55850.1.0"
OID_IN = "1.3.6.1.4.1.55850.2.0"
OID_OUT = "1.3.6.1.4.1.55850.3.0"

ELEMENTOS = {
    1: ("R7", "router"), 2: ("R8", "router"), 3: ("R13", "switch"), 4: ("R14", "switch"),
    5: ("R1", "switch"), 6: ("R2", "switch"), 7: ("MT1", "mikrotik"), 8: ("MT2", "mikrotik"),
}
SYS_DESCR = {
    "router": "MLARI-LAB Simulated Router (laboratorio, no es un dispositivo real)",
    "switch": "MLARI-LAB Simulated Switch (laboratorio, no es un dispositivo real)",
    "mikrotik": "MLARI-LAB Simulated MikroTik RouterOS (laboratorio, no es un dispositivo real)",
}


def _ramp(valor_base: float, valor_falla: float | None, progreso: float) -> float | None:
    if valor_falla is None:
        # Objetivo "sin valor" (p. ej. interfaz caída: no hay latencia que medir).
        return None if progreso >= 1.0 else valor_base
    progreso = max(0.0, min(1.0, progreso))
    return valor_base + (valor_falla - valor_base) * progreso


def _actualizar_baseline_periodicamente(community: str) -> None:
    while True:
        try:
            _paso_baseline()
        except Exception as exc:  # un error puntual no debe detener la simulación
            print(f"[snmp_agent_sim] error actualizando estado: {exc}", file=sys.stderr)
        time.sleep(5)


def _paso_baseline() -> None:
    estado = estado_mod.cargar()
    for codigo, valores in estado.items():
        falla = valores.get("falla_activa")
        base = estado_mod.BASELINE.get(codigo, {})
        if falla:
            transcurrido = time.time() - falla["inicio_ts"]
            progreso = transcurrido / max(1, falla["duracion_s"])
            for campo in ("cpu_pct", "trafico_in_bps", "trafico_out_bps", "latencia_ms", "perdida_pct", "jitter_ms"):
                if campo in falla.get("objetivo", {}):
                    valores[campo] = _ramp(base.get(campo, 0), falla["objetivo"][campo], progreso)
            if progreso >= 1.0 and falla.get("auto_resolver"):
                valores["falla_activa"] = None
        else:
            for campo in ("cpu_pct", "trafico_in_bps", "trafico_out_bps"):
                if campo in base:
                    ruido = 1 + random.uniform(-0.05, 0.05)
                    valores[campo] = max(0, base[campo] * ruido)
    estado_mod.guardar(estado)


class AgenteSNMP(asyncio.DatagramProtocol):
    def __init__(self, codigo: str, tipo: str, community: str):
        self.codigo = codigo
        self.tipo = tipo
        self.community = community
        self.transport = None

    def connection_made(self, transport) -> None:
        self.transport = transport

    def datagram_received(self, data: bytes, addr) -> None:
        try:
            msg_ver = api.decodeMessageVersion(data)
        except Exception:
            return
        if msg_ver not in api.protoModules:
            return
        p_mod = api.protoModules[msg_ver]
        try:
            req_msg, _ = decoder.decode(data, asn1Spec=p_mod.Message())
        except Exception:
            return
        if p_mod.apiMessage.getCommunity(req_msg) != self.community.encode():
            return
        req_pdu = p_mod.apiMessage.getPDU(req_msg)
        if not req_pdu.isSameTypeWith(p_mod.GetRequestPDU()):
            return

        estado = estado_mod.cargar().get(self.codigo, {})
        var_binds = []
        for oid, _ in p_mod.apiPDU.getVarBinds(req_pdu):
            oid_str = str(oid)
            if oid_str == SYS_DESCR_OID:
                var_binds.append((oid, p_mod.OctetString(SYS_DESCR[self.tipo])))
            elif oid_str == OID_CPU:
                var_binds.append((oid, p_mod.Integer(int(estado.get("cpu_pct", 0) * 100))))
            elif oid_str == OID_IN:
                var_binds.append((oid, p_mod.Integer(int(estado.get("trafico_in_bps", 0)))))
            elif oid_str == OID_OUT:
                var_binds.append((oid, p_mod.Integer(int(estado.get("trafico_out_bps", 0)))))
            else:
                var_binds.append((oid, p_mod.null))

        rsp_msg = p_mod.apiMessage.getResponse(req_msg)
        rsp_pdu = p_mod.apiMessage.getPDU(rsp_msg)
        p_mod.apiPDU.setVarBinds(rsp_pdu, var_binds)
        self.transport.sendto(encoder.encode(rsp_msg), addr)


async def iniciar() -> None:
    estado_mod.inicializar()
    settings_community = "mlaridemo"
    loop = asyncio.get_running_loop()
    transportes = []
    for elemento_id, (codigo, tipo) in ELEMENTOS.items():
        puerto = 16100 + elemento_id
        transporte, _ = await loop.create_datagram_endpoint(
            lambda codigo=codigo, tipo=tipo: AgenteSNMP(codigo, tipo, settings_community),
            local_addr=("127.0.0.1", puerto),
        )
        transportes.append(transporte)
        print(f"[snmp_agent_sim] {codigo} ({tipo}) escuchando en 127.0.0.1:{puerto}")

    hilo = threading.Thread(target=_actualizar_baseline_periodicamente, args=(settings_community,), daemon=True)
    hilo.start()

    try:
        await asyncio.Event().wait()
    finally:
        for t in transportes:
            t.close()


if __name__ == "__main__":
    asyncio.run(iniciar())
