from __future__ import annotations

from app.models.inventario import Elemento
from app.models.recuperacion import CatalogoAccion
from app.recovery.ssh_client import ejecutar_comandos


def revertir(elemento: Elemento, accion: CatalogoAccion, interfaz: str | None) -> str:
    plantilla = accion.plantilla_reversion or []
    comandos = [c.format(interfaz=interfaz or "") for c in plantilla]
    if not comandos:
        return "sin comandos de reversión definidos para esta acción"
    return ejecutar_comandos(elemento, comandos)
