"""Servidor SSH simulado (CLI tipo Cisco/MikroTik) por elemento, puerto
sim_ssh_port_base + id. Acepta los comandos de db/seed_catalogo.sql y
muestra show running-config / /export para que backup.py tenga algo real
que respaldar. Las interfaces que se "shutdown"/"disable" quedan reflejadas
en lab/estado_simulado.json para que el colector y verify.py las vean.
"""
from __future__ import annotations

import socket
import sys
import threading
from pathlib import Path

import paramiko

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from lab.simuladores import estado as estado_mod  # noqa: E402

HOST_KEY = paramiko.RSAKey.generate(2048)
USUARIO = "mlari"
CONTRASENA_POR_DEFECTO = None  # se recibe por argv al arrancar

ELEMENTOS = {1: "R7", 2: "R8", 3: "R13", 4: "R14", 5: "R1", 6: "R2", 7: "MT1", 8: "MT2"}
TIPO = {"R7": "router", "R8": "router", "R13": "switch", "R14": "switch", "R1": "switch", "R2": "switch", "MT1": "mikrotik", "MT2": "mikrotik"}


class Servidor(paramiko.ServerInterface):
    def __init__(self, contrasena: str):
        self.contrasena = contrasena
        self.evento = threading.Event()

    def check_auth_password(self, username, password):
        return paramiko.AUTH_SUCCESSFUL if username == USUARIO and password == self.contrasena else paramiko.AUTH_FAILED

    def check_channel_request(self, kind, chanid):
        return paramiko.OPEN_SUCCEEDED

    def check_channel_shell_request(self, channel):
        self.evento.set()
        return True

    def check_channel_pty_request(self, *args, **kwargs):
        return True


def _procesar_comando(codigo: str, tipo: str, comando: str, contexto: dict) -> str:
    comando = comando.strip()
    if comando in ("show running-config", "/export"):
        estado = estado_mod.cargar().get(codigo, {})
        return (
            f"! Configuración simulada de {codigo} ({tipo})\n"
            f"! interfaz_admin_up={estado.get('interfaz_admin_up', True)}\n"
            f"hostname {codigo}\n"
        )
    if comando.startswith("interface "):
        contexto["interfaz"] = comando.split(" ", 1)[1]
        return ""
    if comando in ("shutdown", "/interface disable " + contexto.get("interfaz", "")):
        estado_mod.actualizar_elemento(codigo, {"interfaz_admin_up": False, "interfaz_oper_up": False})
        return ""
    if comando in ("no shutdown",) or comando.startswith("/interface enable"):
        falla_fisica = bool(estado_mod.cargar().get(codigo, {}).get("falla_fisica"))
        estado_mod.actualizar_elemento(codigo, {"interfaz_admin_up": True, "interfaz_oper_up": not falla_fisica})
        return ""
    if comando.startswith("clear counters") or comando.startswith("/interface reset-counters"):
        return "Counters cleared"
    if comando.startswith("clear ip route"):
        return "% Esta acción no está autorizada por el motor de decisión (debe bloquearse antes de llegar aquí)"
    if comando in ("configure terminal", "end", "/interface"):
        return ""
    return f"% comando no reconocido en el simulador: {comando}"


def _atender_cliente(client_sock, direccion, codigo: str, contrasena: str) -> None:
    transporte = paramiko.Transport(client_sock)
    transporte.add_server_key(HOST_KEY)
    servidor = Servidor(contrasena)
    try:
        transporte.start_server(server=servidor)
        canal = transporte.accept(20)
        if canal is None:
            return
        servidor.evento.wait(10)
        prompt = f"{codigo}# "
        canal.send(f"MLARI-LAB SSH simulado ({codigo})\r\n{prompt}".encode())
        buffer = ""
        contexto: dict = {}
        tipo = TIPO.get(codigo, "router")
        while True:
            datos = canal.recv(1024)
            if not datos:
                break
            buffer += datos.decode(errors="ignore")
            while "\r" in buffer or "\n" in buffer:
                posiciones = [i for i in (buffer.find("\r"), buffer.find("\n")) if i >= 0]
                indice = min(posiciones)
                comando, buffer = buffer[:indice].strip(), buffer[indice + 1:]
                if buffer.startswith("\n") or buffer.startswith("\r"):
                    buffer = buffer[1:]
                if comando in ("exit", "quit"):
                    return
                if not comando:
                    canal.send(prompt.encode())
                    continue
                salida = _procesar_comando(codigo, tipo, comando, contexto)
                canal.send((comando + "\r\n" + salida + "\r\n" + prompt).encode())
    except Exception:
        pass
    finally:
        try:
            transporte.close()
        except Exception:
            pass


def iniciar(codigo: str, puerto: int, contrasena: str) -> None:
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    sock.bind(("127.0.0.1", puerto))
    sock.listen(5)
    print(f"[ssh_device_sim] {codigo} escuchando en 127.0.0.1:{puerto}")
    while True:
        cliente, direccion = sock.accept()
        threading.Thread(target=_atender_cliente, args=(cliente, direccion, codigo, contrasena), daemon=True).start()


def main() -> None:
    if len(sys.argv) > 1:
        contrasena = sys.argv[1]
    else:
        from dotenv import dotenv_values
        contrasena = dotenv_values(Path(__file__).resolve().parents[2] / ".env").get("SIM_SSH_PASSWORD")
        if not contrasena:
            raise RuntimeError("SIM_SSH_PASSWORD falta en .env")
    estado_mod.inicializar()
    hilos = []
    for elemento_id, codigo in ELEMENTOS.items():
        puerto = 12200 + elemento_id
        hilo = threading.Thread(target=iniciar, args=(codigo, puerto, contrasena), daemon=True)
        hilo.start()
        hilos.append(hilo)
    for hilo in hilos:
        hilo.join()


if __name__ == "__main__":
    main()
