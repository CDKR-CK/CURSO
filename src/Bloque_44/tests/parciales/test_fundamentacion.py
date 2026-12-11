# python -m pytest tests/parciales/test_fundamentacion.py -q

"""Pruebas de la comprobacion de fundamentacion (leccion 43-01), con el
documento de devoluciones de la CHOCOLATERIA CK (doc2) y su cita [docN]."""

from servicio.cadena import SIN_INFORMACION as SIN_INFO
from servicio.fundamentacion import problemas_de_respaldo

PLAZO = [{"fuente": "doc2", "texto": "Devoluciones: dentro de 5 días corridos."}]


def codigos(respuesta, fragmentos):
    problemas = problemas_de_respaldo(respuesta, fragmentos, SIN_INFO)
    return [codigo for codigo, _ in problemas]


def test_copiar_el_fragmento_no_tiene_problemas():
    assert codigos("Devoluciones: dentro de 5 días corridos. [doc2]", PLAZO) == []


def test_una_cifra_que_no_esta_en_el_apoyo_se_detecta():
    assert codigos("Tienes 30 días corridos.", PLAZO) == ["cifra_inventada"]


def test_un_documento_que_no_se_recupero_se_detecta():
    respuesta = "Tienes 5 días según reglas.pdf."
    assert codigos(respuesta, PLAZO) == ["fuente_inventada"]


def test_las_cifras_del_nombre_de_un_documento_no_cuentan():
    respuesta = "Tienes 5 días según reglas_2024.pdf."
    assert codigos(respuesta, PLAZO) == ["fuente_inventada"]


def test_una_cita_a_un_doc_que_no_se_recupero_se_detecta():
    # Propia de la Chocolateria: la respuesta cita [docN] y doc9 no se recupero
    respuesta = "Tienes 5 días corridos. [doc9]"
    assert codigos(respuesta, PLAZO) == ["fuente_inventada"]


def test_responder_sin_fragmentos_se_detecta():
    assert codigos("Sí, vendemos.", []) == ["sin_respaldo"]


def test_admitir_que_no_hay_informacion_es_correcto():
    assert codigos(SIN_INFO, []) == []


def test_contrato_cada_problema_es_codigo_y_detalle_de_texto():
    problemas = problemas_de_respaldo("Sí, 45 días.", [], SIN_INFO)
    assert problemas
    for problema in problemas:
        assert len(problema) == 2
        assert all(isinstance(parte, str) for parte in problema)


def test_limite_no_ve_una_cifra_escrita_con_letras():
    assert codigos("Tienes quince días corridos.", PLAZO) == []
