from servicio.cadena import construir_prompt, ejecutar, recuperar


class ModeloEspia:
    """Guarda el prompt que recibe y devuelve una respuesta fija."""

    def __init__(self):
        self.prompts = []

    def generar(self, prompt):
        self.prompts.append(prompt)
        return "respuesta fija"


def test_recuperar_y_construir_prompt_se_entienden():
    pregunta = "¿Puedo devolver un producto?"
    prompt = construir_prompt(pregunta, recuperar(pregunta))
    assert "se aceptan dentro de 5 días corridos" in prompt
    assert "[doc2]" in prompt


def test_el_modelo_recibe_el_contexto_recuperado():
    espia = ModeloEspia()
    ejecutar("¿Cuánto demora un despacho a Santiago?", modelo=espia)
    assert "tardan 2 días hábiles en la Región Metropolitana" in espia.prompts[0]


def test_cadena_completa_con_el_modelo_simulado():
    texto, fuentes = ejecutar("¿Puedo devolver un producto?")
    assert texto == (
        "Devoluciones: se aceptan dentro de 5 días corridos desde la recepción, "
        "con el producto sellado y su boleta. [doc2]"
    )
    assert fuentes == ["[doc2]"]


def test_una_pregunta_compuesta_recibe_las_dos_respuestas():
    texto, fuentes = ejecutar("¿Cuánto demora el despacho y puedo devolver?")
    assert "2 días hábiles" in texto
    assert "5 días corridos" in texto
    assert fuentes == ["[doc1]", "[doc2]"]
