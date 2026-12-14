"""Pruebas de la eleccion del modelo y del cliente de Gemini (Gate 3).

El componente de respaldo se retiro (docs/respaldos.md). Tres grupos:
  1. Eleccion del modelo: por la variable MODELO o por el campo de la
     consulta; el real sin clave falla a la vista.
  2. Contrato: las mismas pruebas para ModeloSimulado y ModeloReal; las del
     real se omiten (skip) si no hay GEMINI_API_KEY.
  3. Errores de Gemini: se convierten en ModeloNoDisponible sin llamar a la
     red (un modulo falso reemplaza a google-genai) y sin mostrar la clave.
"""

import sys
import types as tipos

import pytest

from servicio import respaldo
from servicio.cadena import (
    SIN_INFORMACION,
    ModeloSimulado,
    construir_prompt,
    recuperar,
)
from servicio.respaldo import ModeloNoDisponible, ModeloReal, elegir_modelo

PREGUNTA = "¿Cuánto demora el despacho?"
PROMPT = construir_prompt(PREGUNTA, recuperar(PREGUNTA))
VACIO = construir_prompt("¿Tienen tienda física en Valparaíso?", [])
CLAVE_DE_PRUEBA = "clave-de-prueba"


# --- Eleccion del modelo ---

def test_sin_variable_modelo_atiende_el_real(monkeypatch):
    monkeypatch.delenv("MODELO")
    monkeypatch.setenv("GEMINI_API_KEY", CLAVE_DE_PRUEBA)
    assert elegir_modelo().nombre == "real"


def test_con_modelo_simulado_atiende_el_simulado():
    assert elegir_modelo().nombre == "simulado"


def test_el_campo_de_la_consulta_manda_sobre_la_variable(monkeypatch):
    monkeypatch.setenv("MODELO", "real")
    assert elegir_modelo("simulado").nombre == "simulado"


def test_modelo_real_sin_clave_falla_a_la_vista():
    with pytest.raises(ModeloNoDisponible) as error:
        elegir_modelo("real")
    assert "GEMINI_API_KEY" in str(error.value)


def test_un_modelo_desconocido_en_la_variable_falla(monkeypatch):
    monkeypatch.setenv("MODELO", "otro")
    with pytest.raises(ModeloNoDisponible) as error:
        elegir_modelo()
    assert "real o simulado" in str(error.value)


def test_sin_cliente_integrado_no_atiende_el_real(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", CLAVE_DE_PRUEBA)
    monkeypatch.setattr(respaldo, "CLIENTE_INTEGRADO", False)
    with pytest.raises(ModeloNoDisponible) as error:
        elegir_modelo("real")
    assert "cliente" in str(error.value)
    assert CLAVE_DE_PRUEBA not in str(error.value)


def test_el_respaldo_ya_no_existe():
    assert not hasattr(respaldo, "ModeloRespaldo")


# --- Contrato: las mismas pruebas para cada implementacion ---

def implementaciones():
    return [
        pytest.param(ModeloSimulado, id="simulado"),
        pytest.param(ModeloReal, id="real"),
    ]


@pytest.fixture
def modelo(request):
    clase = request.param
    if clase is ModeloReal:
        request.getfixturevalue("clave_real")  # se omite si no hay clave
    return clase()


@pytest.mark.parametrize("modelo", implementaciones(), indirect=True)
def test_contrato_devuelve_un_texto(modelo):
    texto = modelo.generar(PROMPT)
    assert isinstance(texto, str) and texto


@pytest.mark.parametrize("modelo", implementaciones(), indirect=True)
def test_contrato_sin_contexto_dice_que_no_sabe(modelo):
    assert modelo.generar(VACIO) == SIN_INFORMACION


@pytest.mark.parametrize("modelo", implementaciones(), indirect=True)
def test_contrato_tiene_un_nombre_que_se_puede_mostrar(modelo):
    assert modelo.nombre in {"simulado", "real"}


# --- Errores de Gemini, con un modulo falso (sin red) ---

class ErrorDeApi(Exception):
    def __init__(self, code):
        super().__init__(f"error {code} con {CLAVE_DE_PRUEBA}")
        self.code = code


def instalar_gemini_falso(monkeypatch, falla):
    """Reemplaza google.genai por un modulo que falla como se le pide."""

    class Modelos:
        def generate_content(self, **_):
            raise falla

    class Cliente:
        def __init__(self, **_):
            self.models = Modelos()

    genai = tipos.ModuleType("google.genai")
    genai.Client = Cliente
    genai.errors = tipos.SimpleNamespace(APIError=ErrorDeApi)
    genai.types = tipos.SimpleNamespace(
        HttpOptions=lambda **_: None,
        GenerateContentConfig=lambda **_: None,
    )
    google = tipos.ModuleType("google")
    google.genai = genai
    monkeypatch.setitem(sys.modules, "google", google)
    monkeypatch.setitem(sys.modules, "google.genai", genai)
    monkeypatch.setenv("GEMINI_API_KEY", CLAVE_DE_PRUEBA)


@pytest.mark.parametrize(
    "codigo, motivo",
    [(429, "cuota"), (400, "clave"), (503, "no esta disponible")],
)
def test_un_error_de_gemini_es_modelo_no_disponible(
    monkeypatch, codigo, motivo
):
    instalar_gemini_falso(monkeypatch, ErrorDeApi(codigo))
    with pytest.raises(ModeloNoDisponible) as error:
        ModeloReal().generar(PROMPT)
    assert motivo in str(error.value)
    assert str(codigo) in str(error.value)
    assert CLAVE_DE_PRUEBA not in str(error.value)


def test_una_red_caida_es_modelo_no_disponible(monkeypatch):
    instalar_gemini_falso(monkeypatch, TimeoutError("sin red"))
    with pytest.raises(ModeloNoDisponible) as error:
        ModeloReal().generar(PROMPT)
    assert "TimeoutError" in str(error.value)


def test_sin_contexto_el_real_no_llama_a_gemini(monkeypatch):
    instalar_gemini_falso(monkeypatch, AssertionError("no debia llamar"))
    assert ModeloReal().generar(VACIO) == SIN_INFORMACION
