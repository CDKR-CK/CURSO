import unicodedata

from servicio.contratos import Fragmento, exigir


K = 3  # maximo de documentos que respaldan una respuesta (igual que la recuperacion k=3)

SIN_INFORMACION = "No tengo información suficiente para responder esa pregunta."

# Instruccion del prompt, en una constante para ajustarla con bitacora (Bloque 40)
INSTRUCCION = "Responde usando todo el contexto y cita cada documento. Si no alcanza, dilo."

# Corpus de la Chocolateria: cada documento con su id, sus palabras clave
# (minusculas y sin tildes) y su texto oficial
MANUAL = [
    {
        "fuente": "doc1",
        "palabras": ("despacho", "envio", "entrega", "demora", "region"),
        "texto": "Despachos: tardan 2 días hábiles en la Región Metropolitana y de 3 a 5 "
                 "días hábiles en otras regiones. Son gratis en compras desde $30.000.",
    },
    {
        "fuente": "doc2",
        "palabras": ("devol", "reembols"),
        "texto": "Devoluciones: se aceptan dentro de 5 días corridos desde la recepción, "
                 "con el producto sellado y su boleta.",
    },
    {
        "fuente": "doc3",
        "palabras": ("alergen", "mani", "traza", "soya", "leche", "frutos secos"),
        "texto": "Alérgenos: todos los productos contienen leche y soya. Se elaboran en una "
                 "planta que procesa maní y frutos secos, por lo que pueden contener trazas "
                 "de ambos.",
    },
    {
        "fuente": "doc4",
        "palabras": ("conserv", "guardar", "temperatura", "duran"),
        "texto": "Conservación: los chocolates se guardan entre 15 °C y 18 °C, lejos de la "
                 "luz y la humedad. Duran 6 meses; las trufas, 30 días.",
    },
    {
        "fuente": "doc5",
        "palabras": ("ch-1001",),
        "texto": "Pedido CH-1001: en tránsito, llega en 2 días hábiles. Contiene 2 cajas "
                 "de trufas.",
    },
    {
        "fuente": "doc6",
        "palabras": ("ch-1002",),
        "texto": "Pedido CH-1002: entregado. Contiene 1 caja de bombones surtidos.",
    },
    {
        "fuente": "doc7",
        "palabras": ("trufa",),
        "texto": "Producto: caja de trufas. Precio: $12.900.",
    },
    {
        "fuente": "doc8",
        "palabras": ("bombon",),
        "texto": "Producto: caja de bombones surtidos. Precio: $9.900.",
    },
    {
        "fuente": "doc9",
        "palabras": ("amargo",),
        "texto": "Producto: barra de chocolate amargo. Precio: $3.500.",
    },
    {
        "fuente": "doc10",
        "palabras": ("alfajor",),
        "texto": "Producto: caja de alfajores. Precio: $7.500.",
    },
]


def _normalizar(texto):
    """Minusculas y sin tildes, para comparar palabras clave."""
    sin_tildes = unicodedata.normalize("NFD", texto.lower())
    return "".join(c for c in sin_tildes if unicodedata.category(c) != "Mn")


def recuperar(pregunta):
    """Devuelve hasta K documentos del corpus que sirven a la pregunta."""
    consulta = _normalizar(pregunta)
    return [
        {"fuente": e["fuente"], "texto": e["texto"]}
        for e in MANUAL
        if any(palabra in consulta for palabra in e["palabras"])
    ][:K]


def construir_prompt(pregunta, fragmentos):
    """Arma el texto que se le entrega al modelo: una linea por documento, con su cita."""
    contexto = "\n".join(f"- {f['texto']} [{f['fuente']}]" for f in fragmentos)
    return (
        f"{INSTRUCCION}\n"
        f"Contexto:\n{contexto}\n"
        f"Pregunta: {pregunta}"
    )


class ModeloSimulado:
    """Modelo sin red ni clave: usa la primera linea del contexto, o todas
    si la instruccion pide "todo el contexto"."""

    nombre = "simulado"  # lo muestra /salud en modelo_activo

    def generar(self, prompt):
        instruccion, _, resto = prompt.partition("Contexto:\n")
        contexto, _, _ = resto.partition("\nPregunta:")
        lineas = [
            ln[2:] for ln in contexto.splitlines() if ln[:2] == "- "
        ]
        if not lineas:
            return SIN_INFORMACION
        if "todo el contexto" in instruccion:
            return " ".join(lineas)
        return lineas[0]


def empaquetar(texto, fragmentos):
    """Devuelve el texto y las fuentes con la forma [docN], sin repetir."""
    fuentes = []
    for fragmento in fragmentos:
        etiqueta = f"[{fragmento['fuente']}]"
        if etiqueta not in fuentes:
            fuentes.append(etiqueta)
    return texto, fuentes


def ejecutar(pregunta, modelo=None):
    modelo = modelo or ModeloSimulado()
    fragmentos = recuperar(pregunta)
    exigir(list[Fragmento], fragmentos, "recuperar")
    prompt = construir_prompt(pregunta, fragmentos)
    texto = modelo.generar(prompt)
    exigir(str, texto, "generar")
    return empaquetar(texto, fragmentos)


# Bloque 42 (leccion 42-02): el defecto de la tilde escrita como signo suelto
# ("envi\u0301o") no existe en la CHOCOLATERIA CK: _normalizar ya descompone el
# texto (NFD) y descarta los signos combinantes (categoria Mn), y las palabras
# clave del corpus estan sin tildes. Lo comprueba
# test_tilde_como_signo_suelto_se_trata_como_tilde (tests/parciales/test_recuperar.py).
# La version con el recuperar de la leccion esta en cadena.ori.