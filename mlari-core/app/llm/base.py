from __future__ import annotations

import json
from abc import ABC, abstractmethod

from app.llm.anonymizer import anonimizar
from app.llm.prompts import INSTRUCCION_SISTEMA, construir_prompt_usuario
from app.schemas.diagnostico import DiagnosticoLLMSalida


class LLMProvider(ABC):
    nombre: str
    modelo: str

    @abstractmethod
    def _llamar(self, prompt_sistema: str, prompt_usuario: str) -> str:
        """Devuelve el texto crudo de respuesta del proveedor."""

    def diagnosticar(self, evidencias: dict, catalogo_codigos: list[str]) -> DiagnosticoLLMSalida:
        evidencias_seguras = anonimizar(evidencias)
        prompt_usuario = construir_prompt_usuario(evidencias_seguras, catalogo_codigos)

        for intento in range(2):
            crudo = self._llamar(INSTRUCCION_SISTEMA, prompt_usuario)
            try:
                datos = json.loads(_extraer_json(crudo))
                return DiagnosticoLLMSalida(**datos)
            except Exception:
                if intento == 1:
                    return DiagnosticoLLMSalida(
                        hechos=[], hipotesis=[], limitaciones=["el proveedor no devolvió JSON válido tras reintentar"],
                        accion_recomendada="escalar", confianza=0.0,
                        explicacion="Respuesta no interpretable del LLM; se escala por seguridad.",
                    )
        raise RuntimeError("inalcanzable")


def _extraer_json(texto: str) -> str:
    inicio = texto.find("{")
    fin = texto.rfind("}")
    if inicio == -1 or fin == -1:
        raise ValueError("no se encontró JSON en la respuesta")
    return texto[inicio : fin + 1]
