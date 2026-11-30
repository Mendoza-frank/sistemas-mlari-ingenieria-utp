"""Asistente de lenguaje natural de solo lectura (CU asistente). Reutiliza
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
from app.models.inventario import Elemento
from app.models.series import Medicion
from app.security import cualquier_rol

router = APIRouter(prefix="/asistente", tags=["asistente"])

INSTRUCCION = (
    "Eres MLARI IA, asistente técnico de solo lectura de Cable Milenio S.A.C. "
    "Responde en español, usando solo el contexto JSON entregado. No inventes datos. "
    "Nunca ejecutas acciones ni cambios de red; solo informas y recomienda."
)


class PreguntaEntrada(BaseModel):
    pregunta: str
    historial: list[dict] = []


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
        })

    proveedor = proveedor_activo()
    contexto_seguro = anonimizar({"observado_en": str(dt.datetime.now()), "elementos": contexto})
    try:
        texto = proveedor._llamar(INSTRUCCION, f"Contexto: {contexto_seguro}\nPregunta: {entrada.pregunta}")
    except Exception:
        return {"error": "El proveedor de IA no respondió. MLARI sigue funcionando normalmente."}
    return {"respuesta": texto, "proveedor": proveedor.nombre}
