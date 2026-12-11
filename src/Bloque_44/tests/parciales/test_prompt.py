from servicio.cadena import construir_prompt

# Fragmentos escritos a mano, con la forma que entrega recuperar
FRAGMENTOS = [
    {"fuente": "doc7", "texto": "Producto: caja de trufas. Precio: $12.900."},
    {"fuente": "doc8", "texto": "Producto: caja de bombones surtidos. Precio: $9.900."},
]


def test_el_prompt_incluye_la_pregunta_y_el_contexto():
    prompt = construir_prompt("¿Cuánto cuestan las trufas?", FRAGMENTOS[:1])
    assert "Pregunta: ¿Cuánto cuestan las trufas?" in prompt
    assert "- Producto: caja de trufas. Precio: $12.900. [doc7]" in prompt


def test_varios_fragmentos_van_uno_por_linea():
    prompt = construir_prompt("Precios", FRAGMENTOS)
    assert (
        "Contexto:\n"
        "- Producto: caja de trufas. Precio: $12.900. [doc7]\n"
        "- Producto: caja de bombones surtidos. Precio: $9.900. [doc8]\n"
        "Pregunta:"
    ) in prompt


def test_contexto_vacio_deja_la_etiqueta_sin_lineas():
    prompt = construir_prompt("¿Tienen tienda física?", [])
    assert "Contexto:\n\nPregunta: ¿Tienen tienda física?" in prompt


def test_contrato_el_prompt_es_un_texto():
    for fragmentos in ([], FRAGMENTOS[:1], FRAGMENTOS):
        assert isinstance(construir_prompt("Pregunta", fragmentos), str)
