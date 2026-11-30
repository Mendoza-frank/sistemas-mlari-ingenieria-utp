"""Configuración central de MLARI Core, leída de .env (ver .env.example)."""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=str(ROOT / ".env"), extra="ignore")

    # Seguridad interna PHP <-> FastAPI
    mlari_api_token: str = "change-me"

    # Base de datos "mlari"
    db_mlari_host: str = "127.0.0.1"
    db_mlari_port: int = 3306
    db_mlari_name: str = "mlari"
    db_mlari_user: str = "mlari_app"
    db_mlari_password: str = ""

    # Cacti / RRDtool
    rrdtool_bin: str = "rrdtool"
    cacti_rra_path: str = "../rra"
    cacti_base_url: str = "http://localhost/cacti"

    # SNMP / SSH reales
    snmp_community: str = "public"
    snmp_port: int = 161
    ssh_user: str = ""
    ssh_password: str = ""
    ssh_port: int = 22

    # Simuladores
    sim_snmp_host: str = "127.0.0.1"
    sim_snmp_port_base: int = 16100
    sim_snmp_community: str = "mlaridemo"
    sim_ssh_host: str = "127.0.0.1"
    sim_ssh_port_base: int = 12200
    sim_ssh_user: str = "mlari"
    sim_ssh_password: str = ""

    # LLM
    llm_provider: str = "ollama"
    ollama_host: str = "http://localhost:11434"
    ollama_model: str = "llama3.2:3b"
    gemini_model: str = "gemini-3.5-flash-lite"

    # ML / detección
    horizon_min: int = 30
    confidence_threshold: float = 0.6
    window_min: int = 15
    window_min_completeness_pct: float = 80.0
    poll_interval_sec: int = 60
    infer_interval_min: int = 5
    max_reintentos: int = 2

    # API
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    tz: str = "America/Lima"

    @property
    def sqlalchemy_url(self) -> str:
        return (
            f"mysql+pymysql://{self.db_mlari_user}:{self.db_mlari_password}"
            f"@{self.db_mlari_host}:{self.db_mlari_port}/{self.db_mlari_name}?charset=utf8mb4"
        )


@lru_cache
def get_settings() -> Settings:
    return Settings()
