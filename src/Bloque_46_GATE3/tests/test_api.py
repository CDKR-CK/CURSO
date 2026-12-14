"""Pruebas de la API por HTTP en memoria (Gate 3): /salud, el campo
"modelo" de /consulta, el saludo y el 503 del modelo real sin clave.

Usan el modelo simulado (tests/conftest.py). Las dos ultimas llaman a
Gemini y se omiten si no hay GEMINI_API_KEY.
"""

import pytest
from fastapi.testclient import TestClient

from servicio.cadena import SALUDO, SIN_INFORMACION
from servicio.main import app

PLAZO = "¿Cuál es el plazo para devolver?"


@pytest.fixture
def cliente():
    return TestClient(app)


def test_salud_dice_que_modelo_atiende(cliente):
    r = cliente.get("/salud")
    assert r.status_code == 200
    datos = r.json()
    assert datos["estado"] == "ok"
    assert datos["modelo_activo"] == "simulado"
    assert datos["gemini_modelo"] == "gemini-3.5-flash-lite"


def test_salud_con_modelo_real_sin_clave_responde_503(cliente, monkeypatch):
    monkeypatch.setenv("MODELO", "real")
    r = cliente.get("/salud")
    assert r.status_code == 503
    datos = r.json()
    assert datos["estado"] == "error"
    assert datos["modelo_activo"] == "ninguno"
    assert datos["motivo"] == "falta GEMINI_API_KEY"


def test_la_respuesta_dice_que_modelo_contesto(cliente):
    r = cliente.post("/consulta", json={"pregunta": PLAZO})
    assert r.status_code == 200
    assert r.json()["modelo"] == "simulado"
    assert r.json()["fuentes"] == ["[doc2]"]


def test_el_campo_modelo_simulado_se_respeta(cliente, monkeypatch):
    monkeypatch.setenv("MODELO", "real")  # la variable pide el real...
    r = cliente.post(
        "/consulta", json={"pregunta": PLAZO, "modelo": "simulado"}
    )
    assert r.status_code == 200  # ...pero manda el campo de la consulta
    assert r.json()["modelo"] == "simulado"


def test_un_modelo_invalido_responde_422(cliente):
    r = cliente.post("/consulta", json={"pregunta": PLAZO, "modelo": "gpt"})
    assert r.status_code == 422
    datos = r.json()
    assert datos["codigo"] == "entrada_invalida"
    assert [c["campo"] for c in datos["campos"]] == ["modelo"]
    assert "gpt" not in r.text  # el error no repite lo que se envio


def test_modelo_real_sin_clave_responde_503_claro(cliente):
    r = cliente.post("/consulta", json={"pregunta": PLAZO, "modelo": "real"})
    assert r.status_code == 503
    assert r.json() == {
        "codigo": "modelo_no_disponible",
        "mensaje": "El modelo no esta disponible: falta GEMINI_API_KEY.",
    }


@pytest.mark.parametrize(
    "saludo", ["Hola", "hola!", "Buenas tardes", "Hola, ¿qué tal?"]
)
def test_un_saludo_dice_de_que_temas_puede_ayudar(cliente, saludo):
    r = cliente.post("/consulta", json={"pregunta": saludo})
    assert r.status_code == 200
    datos = r.json()
    assert datos["respuesta"] == SALUDO
    assert datos["fuentes"] == []
    for tema in ("despachos", "devoluciones", "alérgenos", "precios"):
        assert tema in datos["respuesta"]


def test_un_saludo_con_pregunta_se_responde_como_pregunta(cliente):
    r = cliente.post(
        "/consulta", json={"pregunta": "Hola, " + PLAZO}
    )
    assert r.json()["fuentes"] == ["[doc2]"]


# --- Con Gemini de verdad: se omiten sin GEMINI_API_KEY ---

def test_gemini_responde_con_su_fuente(cliente, clave_real):
    r = cliente.post("/consulta", json={"pregunta": PLAZO, "modelo": "real"})
    assert r.status_code == 200, r.text
    datos = r.json()
    assert datos["modelo"] == "real"
    assert datos["fuentes"] == ["[doc2]"]
    assert "5" in datos["respuesta"]


def test_gemini_no_inventa_lo_que_el_corpus_no_dice(cliente, clave_real):
    r = cliente.post(
        "/consulta",
        json={"pregunta": "¿Venden gift cards?", "modelo": "real"},
    )
    assert r.status_code == 200, r.text
    assert r.json()["respuesta"] == SIN_INFORMACION
    assert r.json()["fuentes"] == []
