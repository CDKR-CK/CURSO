from servicio.cadena import K, recuperar

DEVOLUCIONES = (
    "Devoluciones: se aceptan dentro de 5 días corridos desde la recepción, "
    "con el producto sellado y su boleta."
)


def test_devolucion_trae_el_documento_de_devoluciones():
    fragmentos = recuperar("¿Puedo devolver un producto?")
    textos = [f["texto"] for f in fragmentos]
    assert textos == [DEVOLUCIONES]


def test_despacho_trae_el_documento_de_despachos():
    fragmentos = recuperar("¿Cuánto demora un despacho a Santiago?")
    assert [f["fuente"] for f in fragmentos] == ["doc1"]
    assert fragmentos[0]["texto"].startswith("Despachos: tardan 2 días")


def test_pregunta_fuera_de_la_tienda_no_trae_nada():
    assert recuperar("¿Tienen tienda física en Valparaíso?") == []


def test_no_distingue_mayusculas_ni_tildes():
    assert recuperar("DEVOLUCIÓN") == recuperar("devolucion")
    assert recuperar("¿Hacen ENVÍOS?") == recuperar("hacen envios")


def test_trae_como_maximo_k_documentos():
    fragmentos = recuperar("Precio de trufas, bombones, amargo y alfajores")
    assert len(fragmentos) == K
    assert [f["fuente"] for f in fragmentos] == ["doc7", "doc8", "doc9"]


def test_contrato_cada_fragmento_tiene_fuente_y_texto():
    preguntas = (
        "devolver",
        "despacho",
        "alérgenos y conservación de las trufas",
        "pedido CH-1001",
        "¿Tienen tienda física?",
    )
    for pregunta in preguntas:
        fragmentos = recuperar(pregunta)
        assert isinstance(fragmentos, list)
        for fragmento in fragmentos:
            assert set(fragmento) == {"fuente", "texto"}
            assert all(isinstance(v, str) for v in fragmento.values())


def test_entrega_trae_el_documento_de_despachos():
    fragmentos = recuperar("¿Cuánto tarda la entrega?")
    assert [f["fuente"] for f in fragmentos] == ["doc1"]


def test_leche_trae_el_documento_de_alergenos():
    fragmentos = recuperar("¿Los chocolates contienen leche?")
    assert [f["fuente"] for f in fragmentos] == ["doc3"]


# agregado en bloque 42:
def test_tilde_como_signo_suelto_se_trata_como_tilde():
    suelta = "Cuanto tarda el envi\u0301o?"
    unida = "Cuanto tarda el env\u00edo?"
    assert recuperar(suelta) == recuperar(unida) != []





def test_limitacion_lim_02_otro_idioma_y_sinonimos():
    """Documenta lo que no hace: ver LIM-02 en docs/limitaciones.md
    (observaciones T-05 y T-06 de la prueba de transferencia)."""
    assert recuperar("return policy") == []
    assert recuperar("Cuanto tarda mi pedido?") == []
