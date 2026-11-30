"""Escenario de punta a punta descrito en la sección 14 del prompt maestro.
Requiere: mlari-core corriendo (uvicorn) y el laboratorio simulado arriba.
No inventa resultados: imprime lo que realmente ocurrió en cada paso.
"""
from __future__ import annotations

import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.db import SessionLocal
from app.ml.infer import inferir_todos
from app.models.inventario import Elemento
from app.services.alerts import emitir_alerta
from app.services.collector import recolectar_todos
from app.services.episodes import consolidar_desde_prediccion
from lab.simuladores import fault_injector


def paso(titulo: str) -> None:
    print(f"\n=== {titulo} ===")


def main() -> None:
    db = SessionLocal()
    try:
        paso("1) Verificar laboratorio")
        elemento = db.query(Elemento).filter(Elemento.codigo == "R7").first()
        print(f"Elemento de prueba: {elemento.codigo} ({elemento.tipo}, modo={elemento.modo})")

        paso("2) Inyectar degradación (fase previa) en R7")
        fault_injector.inyectar("R7", "latencia", duracion_min=5, degradacion_min=1)

        paso("3) El colector registra la degradación")
        time.sleep(3)
        resultados = recolectar_todos(db)
        print(f"{len(resultados)} elementos recolectados en este ciclo")

        paso("4) Inferencia ML + detector por umbrales")
        predicciones = inferir_todos(db)
        if not predicciones:
            print("Sin predicciones: ¿hay un modelo activo? Ejecuta primero mlari-core/scripts/train_model.py")
        for p in predicciones:
            if p.elemento_id == elemento.id:
                print(f"Predicción R7: probabilidad={p.probabilidad} positiva={p.positiva} válida={p.valida}")

        paso("5) Episodio y alerta")
        for p in predicciones:
            episodio = consolidar_desde_prediccion(db, p)
            if episodio:
                alerta = emitir_alerta(db, episodio, "ml", p.horizonte_min)
                print(f"Episodio #{episodio.id} ({episodio.estado}) con alerta #{alerta.id}")

        paso("6) Restaurar laboratorio")
        fault_injector.restaurar("R7")
        print("Demo completada. Revisa /episodios/{id} en la API o episodio.php en el panel para el diagnóstico LLM y la decisión.")
    finally:
        db.close()


if __name__ == "__main__":
    main()
