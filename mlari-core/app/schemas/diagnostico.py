from __future__ import annotations

import datetime as dt

from pydantic import BaseModel, ConfigDict, Field


class DiagnosticoLLMSalida(BaseModel):
    """Esquema JSON obligatorio que debe devolver cualquier LLMProvider."""

    hechos: list[str] = Field(default_factory=list)
    hipotesis: list[str] = Field(default_factory=list)
    limitaciones: list[str] = Field(default_factory=list)
    accion_recomendada: str = Field(description='Código del catálogo o "escalar"')
    confianza: float = Field(ge=0, le=1)
    explicacion: str


class DiagnosticoSalida(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    episodio_id: int
    proveedor: str
    modelo_llm: str
    hechos: list[str]
    hipotesis: list[str]
    limitaciones: list[str]
    accion_recomendada_id: int | None
    confianza: float
    ts: dt.datetime
