from __future__ import annotations

import httpx

from app.config import get_settings
from app.llm.base import LLMProvider


class OllamaProvider(LLMProvider):
    nombre = "ollama"

    def __init__(self):
        settings = get_settings()
        self.host = settings.ollama_host
        self.modelo = settings.ollama_model

    def _llamar(self, prompt_sistema: str, prompt_usuario: str) -> str:
        resp = httpx.post(
            f"{self.host}/api/chat",
            json={
                "model": self.modelo,
                "messages": [
                    {"role": "system", "content": prompt_sistema},
                    {"role": "user", "content": prompt_usuario},
                ],
                "stream": False,
                "format": "json",
            },
            timeout=30,
        )
        resp.raise_for_status()
        return resp.json().get("message", {}).get("content", "")
