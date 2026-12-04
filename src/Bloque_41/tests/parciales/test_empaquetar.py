from servicio.cadena import SIN_INFORMACION, empaquetar


def test_devuelve_el_texto_y_las_fuentes():
    fragmentos = [{"fuente": "doc1", "texto": "Despachos: 2 días hábiles."}]
    assert empaquetar("Despachos: 2 días hábiles. [doc1]", fragmentos) == (
        "Despachos: 2 días hábiles. [doc1]",
        ["[doc1]"],
    )


def test_no_repite_fuentes():
    fragmentos = [
        {"fuente": "doc7", "texto": "Trufas."},
        {"fuente": "doc7", "texto": "Trufas, otra vez."},
        {"fuente": "doc8", "texto": "Bombones."},
    ]
    _, fuentes = empaquetar("respuesta", fragmentos)
    assert fuentes == ["[doc7]", "[doc8]"]


def test_sin_fragmentos_no_hay_fuentes():
    assert empaquetar(SIN_INFORMACION, []) == (SIN_INFORMACION, [])


def test_contrato_las_fuentes_son_una_lista_de_textos():
    casos = (
        [],
        [{"fuente": "doc1", "texto": "Uno."}],
        [
            {"fuente": "doc7", "texto": "Uno."},
            {"fuente": "doc8", "texto": "Dos."},
        ],
    )
    for fragmentos in casos:
        texto, fuentes = empaquetar("respuesta", fragmentos)
        assert isinstance(texto, str)
        assert isinstance(fuentes, list)
        assert all(isinstance(f, str) for f in fuentes)
