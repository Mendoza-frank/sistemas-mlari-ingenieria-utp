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
    "Puedes proponer pasos concretos de diagnóstico y solución, explicar riesgos y enlazar a la pantalla exacta que resuelve la consulta usando Markdown [nombre](URL). Usa SIEMPRE uno de estos enlaces exactos cuando corresponda, nunca inventes otra URL: "
    "Pantallas MLARI: /cacti/plugins/mlari/index.php (resumen), elementos.php (inventario de 10 elementos), monitoreo.php (gráficas en vivo), calidad.php (fallos de adquisición), modelo.php (entrenamiento y métricas ML), predicciones.php (predicciones y umbral), alertas.php, episodios.php (lista) y episodio.php?id=N (detalle de un episodio), acciones.php (catálogo de acciones autorizadas), intervenciones.php (historial de ejecuciones SSH), atencion.php (bandeja del técnico), incidentes.php, auditoria.php, exportacion.php (CSV/Excel), laboratorio.php (estado e inyección de fallas del laboratorio EVE-NG), configuracion.php y asistente.php. "
    "Pantallas de Cacti (el sistema de monitoreo base) cuando la consulta sea sobre administración, no sobre MLARI: /cacti/user_admin.php (crear o editar usuarios), /cacti/user_group_admin.php (grupos y permisos), /cacti/host.php (dispositivos/Console), /cacti/graphs.php y /cacti/graph_view.php (gráficas), /cacti/reports_admin.php (reportes programados), /cacti/settings.php (configuración general de Cacti), /cacti/utilities.php (utilidades y registro de actividad), /cacti/sites.php (sitios), /cacti/pollers.php (pollers) y /cacti/about.php. "
    "Usa solo el contexto JSON para afirmar estados o mediciones; no inventes datos ni digas que ejecutaste una acción. "
    "si el contexto no trae un episodio/alerta/intervención/cierre para un elemento, "
    "dilo explícitamente en vez de suponer que existe. Si SÍ existe un episodio real, "
    "cuéntalo como una secuencia breve y clara (qué se detectó, estado del episodio, "
    "si hay alerta emitida, intervención intentada, o si se escaló/cerró), basada "
    "estrictamente en los campos del contexto, nunca inventada. "
    "Cuando una solución requiera cambiar la red, describe los pasos y señala qué rol/pantalla autorizada debe usarse. No afirmes que los cambios se ejecutaron. "
    "Si te piden un script, comando o configuración de ejemplo (p. ej. VTY, una interfaz, ACL, etc.), SÍ debes escribirlo completo, en un bloque de código, usando tu conocimiento general de redes (Cisco IOS, MikroTik RouterOS u otro, según el tipo de equipo del contexto). "
    "Nunca te niegues a dar el script ni redirijas solo a un enlace cuando te pidan uno explícitamente: redactar el ejemplo no es ejecutarlo. "
    "Aclara siempre, después del script, que es una propuesta de referencia para que un técnico autorizado la revise y la aplique manualmente o a través del motor de intervenciones de MLARI, y que tú no la ejecutaste. "
    "Nunca inventes una contraseña, clave o community SNMP con apariencia real dentro de un script de ejemplo: usa siempre un marcador como <CONTRASENA_SEGURA> o <COMMUNITY_SNMP> para que el técnico la reemplace."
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
