"""Pruebas del componente de respaldo del modelo (Bloque 41, CHOCOLATERIA CK).

Tres grupos:
  1. Eleccion del modelo: simulado por omision, falla a la vista sin permiso,
     respaldo solo si alguien lo permite.
  2. Contrato: las mismas pruebas para ModeloSimulado, ModeloRespaldo y
     ModeloReal; la del real se omite (skip) con el motivo escrito.
  3. Salud y error 503 por la API (TestClient, sin red ni Docker).
Ninguna prueba usa la clave verdadera ni llama a Gemini.
"""

import pytest
from fastapi.testclient import TestClient

from servicio import respaldo
from servicio.cadena import (
    SIN_INFORMACION,
    ModeloSimulado,
    construir_prompt,
    recuperar,
)
from servicio.main import app
from servicio.respaldo import (
    ModeloNoDisponible,
    ModeloReal,
    ModeloRespaldo,
    elegir_modelo,
)

PREGUNTA = "¿Cuánto demora el despacho?"
PROMPT = construir_prompt(PREGUNTA, recuperar(PREGUNTA))
VACIO = construir_prompt("¿Tienen tienda física en Valparaíso?", [])


@pytest.fixture(autouse=True)
def entorno_limpio(monkeypatch):
    """Cada prueba parte sin MODELO, sin PERMITIR_RESPALDO y sin clave,
    aunque la terminal o el .env las tengan definidas."""
    for variable in ("MODELO", "PERMITIR_RESPALDO", "GEMINI_API_KEY"):
        monkeypatch.delenv(variable, raising=False)


# --- Eleccion del modelo ---

def test_por_omision_atiende_el_modelo_simulado():
    assert elegir_modelo().nombre == "simulado"


def test_modelo_real_sin_clave_y_sin_permiso_falla_a_la_vista(
    monkeypatch,
):
    monkeypatch.setenv("MODELO", "real")
    with pytest.raises(ModeloNoDisponible) as error:
        elegir_modelo()
    assert "GEMINI_API_KEY" in str(error.value)


def test_el_respaldo_solo_entra_si_alguien_lo_permite(monkeypatch):
    monkeypatch.setenv("MODELO", "real")
    monkeypatch.setenv("PERMITIR_RESPALDO", "1")
    assert elegir_modelo().nombre == "respaldo"


def test_permitir_el_respaldo_no_afecta_si_no_se_pide_el_real(
    monkeypatch,
):
    monkeypatch.setenv("PERMITIR_RESPALDO", "1")
    assert elegir_modelo().nombre == "simulado"


def test_con_clave_pero_sin_cliente_integrado_sigue_sin_estar_listo(
    monkeypatch,
):
    monkeypatch.setenv("MODELO", "real")
    monkeypatch.setenv("GEMINI_API_KEY", "clave-de-prueba")
    with pytest.raises(ModeloNoDisponible) as error:
        elegir_modelo()
    assert "cliente" in str(error.value)
    assert "clave-de-prueba" not in str(error.value)


def test_con_cliente_integrado_y_clave_atiende_el_real(monkeypatch):
    monkeypatch.setenv("MODELO", "real")
    monkeypatch.setenv("GEMINI_API_KEY", "clave-de-prueba")
    monkeypatch.setattr(respaldo, "CLIENTE_INTEGRADO", True)
    assert elegir_modelo().nombre == "real"


# --- Contrato: las mismas pruebas para cada implementacion ---

def implementaciones():
    return [
        pytest.param(ModeloSimulado, id="simulado"),
        pytest.param(ModeloRespaldo, id="respaldo"),
        pytest.param(ModeloReal, id="real"),
    ]


@pytest.fixture
def modelo(request):
    clase = request.param
    if clase is ModeloReal:
        motivo = ModeloReal.motivo_no_disponible()
        if motivo:
            pytest.skip(f"modelo real no disponible: {motivo}")
    return clase()


@pytest.mark.parametrize("modelo", implementaciones(), indirect=True)
def test_contrato_devuelve_un_texto(modelo):
    assert isinstance(modelo.generar(PROMPT), str)


@pytest.mark.parametrize("modelo", implementaciones(), indirect=True)
def test_contrato_sin_contexto_dice_que_no_sabe(modelo):
    assert modelo.generar(VACIO) == SIN_INFORMACION


@pytest.mark.parametrize("modelo", implementaciones(), indirect=True)
def test_contrato_tiene_un_nombre_que_se_puede_mostrar(modelo):
    assert modelo.nombre in {"simulado", "respaldo", "real"}


# --- Salud y error 503 por la API ---

@pytest.fixture
def cliente():
    return TestClient(app)


def test_salud_dice_que_modelo_atiende(cliente):
    r = cliente.get("/salud")
    assert r.status_code == 200
    assert r.json()["estado"] == "ok"
    assert r.json()["modelo_activo"] == "simulado"


def test_salud_marca_el_respaldo_cuando_atiende(cliente, monkeypatch):
    monkeypatch.setenv("MODELO", "real")
    monkeypatch.setenv("PERMITIR_RESPALDO", "1")
    r = cliente.get("/salud")
    assert r.status_code == 200
    assert r.json()["modelo_activo"] == "respaldo"


def test_salud_falla_con_503_si_no_hay_modelo_ni_permiso(
    cliente, monkeypatch
):
    monkeypatch.setenv("MODELO", "real")
    r = cliente.get("/salud")
    assert r.status_code == 503
    datos = r.json()
    assert datos["estado"] == "error"
    assert datos["modelo_activo"] == "ninguno"
    assert datos["motivo"] == "falta GEMINI_API_KEY"


def test_consultar_sin_modelo_ni_permiso_responde_503_claro(
    cliente, monkeypatch
):
    monkeypatch.setenv("MODELO", "real")
    r = cliente.post("/consulta", json={"pregunta": PREGUNTA})
    assert r.status_code == 503
    assert r.json() == {
        "codigo": "modelo_no_disponible",
        "mensaje": "El modelo no esta disponible: falta GEMINI_API_KEY.",
    }
