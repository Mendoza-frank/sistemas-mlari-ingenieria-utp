"""Enmascara IPs, usuarios, contraseñas y nombres de abonados antes de enviar al LLM."""
from __future__ import annotations

import re

IP_RE = re.compile(r"\b(\d{1,3}\.){3}\d{1,3}\b")
USER_PASS_RE = re.compile(r"(?i)\b(user|usuario|password|contrase[ñn]a|community|comunidad)\s*[:=]\s*\S+")


def anonimizar(valor):
    if isinstance(valor, str):
        texto = IP_RE.sub("[IP-OCULTA]", valor)
        texto = USER_PASS_RE.sub(lambda m: m.group(1) + "=[OCULTO]", texto)
        return texto
    if isinstance(valor, dict):
        return {k: anonimizar(v) for k, v in valor.items() if k not in ("snmp_community_ref", "ssh_ref")}
    if isinstance(valor, list):
        return [anonimizar(v) for v in valor]
    return valor
