"""Lectura de series históricas de Cacti vía `rrdtool fetch`, sin tocar ni
leer la base de datos "cacti" (que tiene sus propias credenciales, ya
existentes y sensibles — ver docs/AVANCE.md, sección "decisiones tomadas").

Limitación conocida: mapear un `elemento_id` de MLARI a la ruta exacta del
.rrd de Cacti requiere la tabla `data_template_rrd` de la BD de Cacti o una
convención de nombre de archivo. Esta función recibe la ruta del .rrd
directamente; la resolución de esa ruta a partir de `elemento.cacti_host_id`
queda pendiente hasta tener acceso de lectura explícitamente autorizado a
esa base (no se intentó aquí para no mezclar credenciales de ambas bases).
"""
from __future__ import annotations

import datetime as dt
import subprocess

from app.config import get_settings


def leer_rrd(rrd_path: str, start: str = "-1h", end: str = "now", resolution: int | None = None) -> list[dict]:
    settings = get_settings()
    cmd = [settings.rrdtool_bin, "fetch", rrd_path, "AVERAGE", "--start", start, "--end", end]
    if resolution:
        cmd += ["--resolution", str(resolution)]
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=15)
    if result.returncode != 0:
        raise RuntimeError(f"rrdtool fetch falló: {result.stderr.strip()}")

    lines = [l for l in result.stdout.splitlines() if l.strip()]
    if not lines:
        return []
    campos = lines[0].split()
    filas = []
    for line in lines[1:]:
        if ":" not in line:
            continue
        ts_str, resto = line.split(":", 1)
        valores = resto.split()
        ts = dt.datetime.fromtimestamp(int(ts_str.strip()))
        fila = {"ts": ts}
        for nombre, valor in zip(campos, valores):
            fila[nombre] = None if valor.strip().lower() == "nan" else float(valor)
        filas.append(fila)
    return filas
