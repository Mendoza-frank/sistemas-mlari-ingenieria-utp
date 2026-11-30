"""Ejecución de plantillas de comandos por SSH (Netmiko/Paramiko) contra el
equipo real o su gemelo simulado (ver lab/simuladores/ssh_device_sim.py).
"""
from __future__ import annotations

from netmiko import ConnectHandler

from app.config import get_settings
from app.models.inventario import Elemento

DEVICE_TYPE = {"router": "cisco_ios", "switch": "cisco_ios", "mikrotik": "mikrotik_routeros"}


def _conexion(elemento: Elemento) -> dict:
    settings = get_settings()
    if elemento.modo == "real_lab" and elemento.ip:
        return {
            "device_type": DEVICE_TYPE.get(elemento.tipo, "cisco_ios"),
            "host": elemento.ip, "port": settings.ssh_port,
            "username": settings.ssh_user, "password": settings.ssh_password,
        }
    return {
        "device_type": DEVICE_TYPE.get(elemento.tipo, "cisco_ios"),
        "host": settings.sim_ssh_host, "port": settings.sim_ssh_port_base + elemento.id,
        "username": settings.sim_ssh_user, "password": settings.sim_ssh_password,
    }


def ejecutar_comandos(elemento: Elemento, comandos: list[str]) -> str:
    params = _conexion(elemento)
    salidas = []
    try:
        conn = ConnectHandler(**params, timeout=8, banner_timeout=8, auth_timeout=8)
    except Exception as exc:
        return f"ERROR_CONEXION: {exc}"
    try:
        for cmd in comandos:
            salidas.append(conn.send_command(cmd, strip_prompt=False, strip_command=False))
    finally:
        conn.disconnect()
    return "\n".join(salidas)


def obtener_configuracion(elemento: Elemento) -> str:
    cmd = "/export" if elemento.tipo == "mikrotik" else "show running-config"
    return ejecutar_comandos(elemento, [cmd])
