"""Asistente de apoyo técnico de MLARI (CU asistente). Reutiliza
el proveedor LLM activo pero con una instrucción de texto libre, no el
esquema JSON estricto de diagnostico.py."""
from __future__ import annotations

import datetime as dt

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.db import get_db
from app.llm.anonymizer import anonimizar
from app.llm.gemini_provider import proveedor_activo
from app.models.atencion import Cierre
from app.models.episodios import Alerta, Episodio
from app.models.inventario import Elemento
from app.models.recuperacion import Intervencion
from app.models.series import Medicion
from app.security import cualquier_rol

router = APIRouter(prefix="/asistente", tags=["asistente"])

INSTRUCCION = (
    "Eres MLARI IA, asistente técnico de Cable Milenio S.A.C. Ayudas a comprender alertas, mediciones, episodios y el uso del sistema. "
    "Responde en español formal, con redacción clara, coherente y frases completas. Usa párrafos breves y texto plano; evita asteriscos, emojis y listas decorativas. Contesta de forma directa y ordenada. "
    "Puedes proponer pasos concretos de diagnóstico y solución, explicar riesgos y enlazar a las pantallas MLARI pertinentes usando Markdown [nombre](URL). "
    "Enlaces internos permitidos: /cacti/plugins/mlari/elementos.php, monitoreo.php, calidad.php, modelo.php, predicciones.php, alertas.php, episodios.php, laboratorio.php, configuracion.php, exportacion.php y asistente.php. "
    "Usa solo el contexto JSON para afirmar estados o mediciones; no inventes datos ni digas que ejecutaste una acción. "
    "si el contexto no trae un episodio/alerta/intervención/cierre para un elemento, "
    "dilo explícitamente en vez de suponer que existe. Si SÍ existe un episodio real, "
    "cuéntalo como una secuencia breve y clara (qué se detectó, estado del episodio, "
    "si hay alerta emitida, intervención intentada, o si se escaló/cerró), basada "
    "estrictamente en los campos del contexto, nunca inventada. "
    "Cuando una solución requiera cambiar la red, describe los pasos y señala qué rol/pantalla autorizada debe usarse. No afirmes que los cambios se ejecutaron."
)


class PreguntaEntrada(BaseModel):
    pregunta: str
    historial: list[dict] = []


def _episodio_contexto(db: Session, elemento_id: int) -> dict | None:
    episodio = (
        db.query(Episodio)
        .filter(Episodio.elemento_id == elemento_id)
        .order_by(Episodio.id.desc())
        .first()
    )
    if not episodio:
        return None
    alertas = db.query(Alerta).filter(Alerta.episodio_id == episodio.id).all()
    intervenciones = db.query(Intervencion).filter(Intervencion.episodio_id == episodio.id).all()
    cierre = db.query(Cierre).filter(Cierre.episodio_id == episodio.id).first()
    return {
        "episodio_id": episodio.id, "estado": episodio.estado, "severidad": episodio.severidad,
        "inicio": str(episodio.inicio), "resumen": episodio.resumen,
        "alertas": [{"detector": a.detector, "estado": a.estado, "ts_emision": str(a.ts_emision)} for a in alertas],
        "intervenciones": [{"estado": i.estado, "intento": i.intento} for i in intervenciones],
        "cierre": {"causa": cierre.causa, "resolucion": cierre.resolucion} if cierre else None,
    }


@router.post("", dependencies=[Depends(cualquier_rol)])
def preguntar(entrada: PreguntaEntrada, db: Session = Depends(get_db)):
    elementos = db.query(Elemento).filter(Elemento.activo.is_(True)).all()
    contexto = []
    for e in elementos:
        ultima = db.query(Medicion).filter(Medicion.elemento_id == e.id).order_by(Medicion.ts.desc()).first()
        contexto.append({
            "codigo": e.codigo, "nombre": e.nombre, "tipo": e.tipo, "modo": e.modo,
            "ultima_medicion": {
                "ts": str(ultima.ts) if ultima else None,
                "latencia_ms": float(ultima.latencia_ms) if ultima and ultima.latencia_ms is not None else None,
                "perdida_pct": float(ultima.perdida_pct) if ultima and ultima.perdida_pct is not None else None,
            } if ultima else None,
            "episodio_real": _episodio_contexto(db, e.id),
        })

    proveedor = proveedor_activo()
    contexto_seguro = anonimizar({"observado_en": str(dt.datetime.now()), "elementos": contexto})
    try:
        texto = proveedor._llamar(INSTRUCCION, f"Contexto: {contexto_seguro}\nPregunta: {entrada.pregunta}")
    except Exception:
        return {"error": "El proveedor de IA no respondió. MLARI sigue funcionando normalmente."}
    return {"respuesta": texto, "proveedor": proveedor.nombre}
