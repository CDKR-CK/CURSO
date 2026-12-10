from servicio.cadena import SIN_INFORMACION, ModeloSimulado

# Prompts escritos a mano, con la misma forma que arma construir_prompt
CON_CONTEXTO = (
    "Responde solo con el contexto y cita cada documento. Si no alcanza, dilo.\n"
    "Contexto:\n"
    "- Producto: caja de trufas. Precio: $12.900. [doc7]\n"
    "- Producto: caja de bombones surtidos. Precio: $9.900. [doc8]\n"
    "Pregunta: ¿Cuánto cuestan las trufas y los bombones?"
)
SIN_CONTEXTO = (
    "Responde solo con el contexto y cita cada documento. Si no alcanza, dilo.\n"
    "Contexto:\n"
    "\n"
    "Pregunta: ¿Tienen tienda física en Valparaíso?"
)


def test_responde_con_lo_que_dice_el_contexto():
    respuesta = ModeloSimulado().generar(CON_CONTEXTO)
    # Sin pedir "todo el contexto", el modelo simulado usa la primera linea
    assert respuesta == "Producto: caja de trufas. Precio: $12.900. [doc7]"


def test_sin_contexto_dice_que_no_sabe():
    assert ModeloSimulado().generar(SIN_CONTEXTO) == SIN_INFORMACION


def test_contrato_devuelve_un_texto():
    for prompt in (CON_CONTEXTO, SIN_CONTEXTO):
        assert isinstance(ModeloSimulado().generar(prompt), str)


def test_con_la_instruccion_de_todo_el_contexto_junta_las_lineas():
    prompt = CON_CONTEXTO.replace(
        "Responde solo con el contexto", "Responde usando todo el contexto"
    )
    assert ModeloSimulado().generar(prompt) == (
        "Producto: caja de trufas. Precio: $12.900. [doc7] "
        "Producto: caja de bombones surtidos. Precio: $9.900. [doc8]"
    )
