"""Verifica ICMP, SNMP y SSH de cada elemento de lab/inventario.yaml.

Para cada elemento intenta primero el equipo real y, si no responde, su
gemelo simulado (si está levantado con lab/start_lab.py). Imprime una tabla
y devuelve también la estructura en JSON por stdout si se pasa --json, para
que mlari-core pueda reutilizar la misma lógica de verificación.

No requiere credenciales reales para ejecutarse: si SNMP_COMMUNITY o
SSH_USER/SSH_PASSWORD no están confirmados en .env, esas pruebas se reportan
como "sin credenciales" en vez de fallar con una excepción.
"""
from __future__ import annotations

import json
import os
import platform
import socket
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, asdict
from pathlib import Path

import yaml

try:
    from dotenv import load_dotenv
except ImportError:  # pragma: no cover - el entorno de desarrollo instala python-dotenv
    load_dotenv = None

ROOT = Path(__file__).resolve().parents[1]
INVENTARIO_PATH = Path(__file__).resolve().parent / "inventario.yaml"


def _load_env() -> None:
    if load_dotenv is not None:
        load_dotenv(ROOT / ".env")


@dataclass
class ResultadoElemento:
    codigo: str
    nombre: str
    tipo: str
    icmp: str
    snmp: str
    ssh: str
    modo_efectivo: str


def cargar_inventario() -> list[dict]:
    with open(INVENTARIO_PATH, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f)
    return data["elementos"]


def ping(host: str | None, timeout_s: float = 1.2) -> bool:
    if not host:
        return False
    try:
        if platform.system() == "Windows":
            cmd = ["ping", "-n", "1", "-w", str(int(timeout_s * 1000)), host]
        else:
            cmd = ["ping", "-c", "1", "-W", str(int(timeout_s)), host]
        result = subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=timeout_s + 2)
        return result.returncode == 0
    except Exception:
        return False


def snmp_get_sysdescr(host: str, port: int, community: str, timeout_s: float = 1.5) -> bool:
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
            ObjectType(ObjectIdentity("1.3.6.1.2.1.1.1.0")),
        )
        error_indication, error_status, _, var_binds = next(iterator)
        if error_indication or error_status:
            return False
        return len(var_binds) > 0 and str(var_binds[0][1]) != ""
    except Exception:
        return False


def tcp_open(host: str, port: int | None, timeout_s: float = 1.2) -> bool:
    if not host or not port:
        return False
    try:
        with socket.create_connection((host, port), timeout=timeout_s):
            return True
    except Exception:
        return False


def verificar_elemento(item: dict) -> ResultadoElemento:
    codigo = item["codigo"]
    nombre = item["nombre"]
    tipo = item["tipo"]
    real = item.get("real") or {}
    simulado = item.get("simulado") or {}

    community = os.getenv("SNMP_COMMUNITY")
    ssh_user = os.getenv("SSH_USER")
    ssh_password = os.getenv("SSH_PASSWORD")
    credenciales_pendientes = (not ssh_user or ssh_user == "pendiente-confirmar") or (
        not ssh_password or ssh_password == "pendiente-confirmar"
    )

    icmp_real = ping(real.get("ip"))
    icmp = "real" if icmp_real else ("no_aplica" if tipo == "enlace_wan" else "sin_respuesta")

    snmp_real = bool(real.get("ip")) and community and snmp_get_sysdescr(real["ip"], real.get("snmp_port", 161), community)
    if snmp_real:
        snmp = "real"
    else:
        sim_port = simulado.get("snmp_port")
        snmp_sim = bool(sim_port) and snmp_get_sysdescr(
            os.getenv("SIM_SNMP_HOST", "127.0.0.1"), sim_port, os.getenv("SIM_SNMP_COMMUNITY", "mlaridemo")
        )
        snmp = "simulado" if snmp_sim else "sin_respuesta"

    ssh_real = False
    if real.get("ssh_port") and not credenciales_pendientes:
        ssh_real = tcp_open(real.get("ip"), real.get("ssh_port"))
    if ssh_real:
        ssh = "real"
    else:
        sim_port = simulado.get("ssh_port")
        ssh_sim = bool(sim_port) and tcp_open(os.getenv("SIM_SSH_HOST", "127.0.0.1"), sim_port)
        if ssh_sim:
            ssh = "simulado"
        elif tipo == "enlace_wan":
            ssh = "no_aplica"
        elif credenciales_pendientes:
            ssh = "sin_credenciales"
        else:
            ssh = "sin_respuesta"

    modo_efectivo = "real_lab" if (icmp == "real" and snmp == "real") else "simulado"

    return ResultadoElemento(codigo, nombre, tipo, icmp, snmp, ssh, modo_efectivo)


def main() -> int:
    _load_env()
    inventario = cargar_inventario()
    with ThreadPoolExecutor(max_workers=min(10, len(inventario))) as pool:
        resultados = list(pool.map(verificar_elemento, inventario))

    if "--json" in sys.argv:
        print(json.dumps([asdict(r) for r in resultados], ensure_ascii=False, indent=2))
        return 0

    ancho = {"codigo": 6, "nombre": 28, "tipo": 10, "icmp": 14, "snmp": 14, "ssh": 16, "modo": 10}
    header = (
        f"{'Código':<{ancho['codigo']}} {'Nombre':<{ancho['nombre']}} {'Tipo':<{ancho['tipo']}} "
        f"{'ICMP':<{ancho['icmp']}} {'SNMP':<{ancho['snmp']}} {'SSH':<{ancho['ssh']}} {'Modo':<{ancho['modo']}}"
    )
    print(header)
    print("-" * len(header))
    for r in resultados:
        print(
            f"{r.codigo:<{ancho['codigo']}} {r.nombre:<{ancho['nombre']}} {r.tipo:<{ancho['tipo']}} "
            f"{r.icmp:<{ancho['icmp']}} {r.snmp:<{ancho['snmp']}} {r.ssh:<{ancho['ssh']}} {r.modo_efectivo:<{ancho['modo']}}"
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
