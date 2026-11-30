from __future__ import annotations

import os

import httpx

from app.config import get_settings
from app.llm.base import LLMProvider


class GeminiProvider(LLMProvider):
    nombre = "gemini"

    def __init__(self):
        settings = get_settings()
        self.modelo = settings.gemini_model
        self.api_key = os.getenv("GEMINI_API_KEY", "")

    def _llamar(self, prompt_sistema: str, prompt_usuario: str) -> str:
        if not self.api_key:
            raise RuntimeError("GEMINI_API_KEY no está disponible en el entorno")
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.modelo}:generateContent"
        body = {
            "systemInstruction": {"parts": [{"text": prompt_sistema}]},
            "contents": [{"role": "user", "parts": [{"text": prompt_usuario}]}],
            "generationConfig": {"temperature": 0.1, "maxOutputTokens": 700},
        }
        resp = httpx.post(url, json=body, headers={"x-goog-api-key": self.api_key}, timeout=30)
        resp.raise_for_status()
        data = resp.json()
        partes = data.get("candidates", [{}])[0].get("content", {}).get("parts", [])
        return "".join(p.get("text", "") for p in partes)


def proveedor_activo() -> LLMProvider:
    settings = get_settings()
    if settings.llm_provider == "gemini":
        return GeminiProvider()
    from app.llm.ollama_provider import OllamaProvider

    return OllamaProvider()
