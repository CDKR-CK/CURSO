"""Configuracion comun de las pruebas (Gate 3).

Las pruebas automaticas usan siempre el modelo simulado: sin red ni costo,
aunque la terminal tenga MODELO=real o GEMINI_API_KEY. Solo las pruebas que
piden el fixture clave_real llaman a Gemini, y se omiten si no hay clave.
"""

import os

import pytest

# Se lee al importar, antes de que el fixture automatico la borre
CLAVE_REAL = os.environ.get("GEMINI_API_KEY")


@pytest.fixture(autouse=True)
def modelo_simulado_por_omision(monkeypatch):
    monkeypatch.setenv("MODELO", "simulado")
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)


@pytest.fixture
def clave_real(monkeypatch):
    """Devuelve la clave de Gemini al entorno de la prueba, o la omite."""
    if not CLAVE_REAL:
        pytest.skip("sin GEMINI_API_KEY: no se llama a Gemini")
    monkeypatch.setenv("GEMINI_API_KEY", CLAVE_REAL)
