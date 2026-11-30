"""Autenticación interna PHP -> FastAPI y control de acceso por rol.

El login y los realms viven en Cacti/plugins/mlari (PHP). FastAPI no vuelve a
autenticar al usuario final: confía en que el plugin PHP ya validó la sesión
y el rol, y exige dos cabeceras en cada llamada:

  X-MLARI-Token: MLARI_API_TOKEN compartido (ver .env)
  X-MLARI-Role:  Administrador | Operador | Tecnico | Investigador

Si el token no coincide, 401. Si el rol no alcanza para el endpoint, 403.
"""
from __future__ import annotations

from fastapi import Header, HTTPException, status

from app.config import get_settings

ROLES = ("Administrador", "Operador", "Tecnico", "Investigador")

# Jerarquía de lo que cada rol puede hacer, de menor a mayor privilegio.
_RANK = {"Investigador": 0, "Operador": 1, "Tecnico": 2, "Administrador": 3}


def verificar_token(x_mlari_token: str = Header(...)) -> None:
    settings = get_settings()
    if x_mlari_token != settings.mlari_api_token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token interno inválido")


def rol_actual(x_mlari_role: str = Header(...)) -> str:
    if x_mlari_role not in ROLES:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Rol MLARI no reconocido")
    return x_mlari_role


def requiere_rol_minimo(rol_minimo: str):
    def dependencia(x_mlari_token: str = Header(...), x_mlari_role: str = Header(...)) -> str:
        verificar_token(x_mlari_token)
        rol = rol_actual(x_mlari_role)
        if _RANK[rol] < _RANK[rol_minimo]:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=f"Requiere rol {rol_minimo} o superior")
        return rol

    return dependencia


# Dependencias listas para usar en los routers.
cualquier_rol = requiere_rol_minimo("Investigador")
rol_operador = requiere_rol_minimo("Operador")
rol_tecnico = requiere_rol_minimo("Tecnico")
rol_administrador = requiere_rol_minimo("Administrador")
