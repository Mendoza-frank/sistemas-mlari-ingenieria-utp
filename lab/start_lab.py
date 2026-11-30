"""Levanta el agente SNMP simulado y el servidor SSH simulado de los 8
elementos de equipo del laboratorio (los 2 enlaces WAN no tienen SSH propio)."""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PYTHON = Path(sys.executable)


def main() -> None:
    procesos = [
        subprocess.Popen([str(PYTHON), str(ROOT / "simuladores" / "snmp_agent_sim.py")]),
        subprocess.Popen([str(PYTHON), str(ROOT / "simuladores" / "ssh_device_sim.py"), "mlari-lab"]),
    ]
    print("[start_lab] laboratorio simulado iniciado (SNMP + SSH). Ctrl+C para detener.")
    try:
        for p in procesos:
            p.wait()
    except KeyboardInterrupt:
        for p in procesos:
            p.terminate()


if __name__ == "__main__":
    main()
