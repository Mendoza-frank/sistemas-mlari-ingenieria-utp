"""Fixtures compartidas de pytest para mlari-core.

Cada test corre dentro de una transacción que se revierte al terminar, para
no dejar datos de prueba en la base "mlari" real (no hay una base de datos
de pruebas separada en este sprint).
"""
import sys
from pathlib import Path

import pytest

MLARI_CORE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(MLARI_CORE))

from app.db import engine  # noqa: E402
from app.models.inventario import Elemento  # noqa: E402
from sqlalchemy.orm import Session  # noqa: E402


@pytest.fixture()
def db():
    connection = engine.connect()
    transaction = connection.begin()
    session = Session(bind=connection)
    try:
        yield session
    finally:
        session.close()
        transaction.rollback()
        connection.close()


@pytest.fixture()
def elemento_prueba(db):
    elemento = Elemento(
        codigo="TEST-ELEM",
        nombre="Elemento de prueba",
        tipo="router",
        ip=None,
        modo="simulado",
        activo=True,
        origen="SINTETICO",
    )
    db.add(elemento)
    db.flush()
    return elemento
