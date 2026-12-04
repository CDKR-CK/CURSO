import pytest

from servicio import cadena
from servicio.contratos import ContratoIncumplido, Fragmento, exigir


class ModeloQueDevuelveUnObjeto:
    def generar(self, prompt):
        return {"respuesta": "Devoluciones: se aceptan dentro de 5 días. [doc2]"}


def test_un_fragmento_correcto_cumple_el_contrato():
    fragmentos = [{"fuente": "doc2", "texto": "Devoluciones: 5 días."}]
    exigir(list[Fragmento], fragmentos, "recuperar")


def test_un_campo_con_otro_nombre_nombra_al_componente():
    fragmentos = [{"fuente": "doc2", "contenido": "Devoluciones: 5 días."}]
    with pytest.raises(ContratoIncumplido) as error:
        exigir(list[Fragmento], fragmentos, "recuperar")
    mensaje = str(error.value)
    assert mensaje.startswith("recuperar no cumple su contrato")
    assert "0.texto: Field required" in mensaje
    assert "0.contenido: Extra inputs are not permitted" in mensaje


def test_el_mensaje_no_incluye_el_contenido_recibido():
    fragmentos = [{"fuente": "doc2", "contenido": "SECRETO"}]
    with pytest.raises(ContratoIncumplido) as error:
        exigir(list[Fragmento], fragmentos, "recuperar")
    assert "SECRETO" not in str(error.value)


def test_la_cadena_rechaza_un_recuperador_con_otro_contrato(
    monkeypatch,
):
    monkeypatch.setattr(
        cadena, "recuperar", lambda pregunta: [{"contenido": "x"}]
    )
    with pytest.raises(ContratoIncumplido) as error:
        cadena.ejecutar("¿Puedo devolver un producto?")
    assert "recuperar" in str(error.value)


def test_la_cadena_rechaza_un_modelo_que_devuelve_un_objeto():
    modelo = ModeloQueDevuelveUnObjeto()
    with pytest.raises(ContratoIncumplido) as error:
        cadena.ejecutar(
            "¿Puedo devolver un producto?", modelo=modelo
        )
    assert "generar" in str(error.value)
