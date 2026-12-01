from __future__ import annotations

import datetime as dt

from fastapi import APIRouter, Depends, Header, HTTPException, Query
from fastapi.responses import Response
from sqlalchemy.orm import Session

from app.db import get_db
from app.security import cualquier_rol
from app.services.audit import registrar as auditar
from app.services.export import exportar_csv, exportar_xlsx

router = APIRouter(prefix="/exportar", tags=["exportacion"])


@router.get("", dependencies=[Depends(cualquier_rol)])
def exportar(
    tipo: str,
    formato: str = Query(default="csv", pattern="^(csv|xlsx)$"),
    desde: dt.datetime | None = None,
    hasta: dt.datetime | None = None,
    db: Session = Depends(get_db),
    x_mlari_role: str = Header(...),
    x_mlari_user: str | None = Header(default=None),
):
    hasta = hasta or dt.datetime.now()
    desde = desde or (hasta - dt.timedelta(days=30))
    try:
        contenido = exportar_csv(db, tipo, desde, hasta) if formato == "csv" else exportar_xlsx(db, tipo, desde, hasta)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    auditar(db, usuario=x_mlari_user or "desconocido", rol=x_mlari_role, accion="exportar", entidad=tipo,
            detalle={"formato": formato, "desde": str(desde), "hasta": str(hasta)})
    if formato == "csv":
        return Response(contenido, media_type="text/csv", headers={"Content-Disposition": f"attachment; filename={tipo}.csv"})
    return Response(
        contenido, media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f"attachment; filename={tipo}.xlsx"},
    )
