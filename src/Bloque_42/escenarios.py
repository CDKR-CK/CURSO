"""Escenarios de extremo a extremo del asistente de la CHOCOLATERIA CK.

Cada escenario es una pregunta y lo que se espera de la respuesta, escrito antes
de ejecutar. Los textos esperados se escriben igual que en el corpus
(servicio/cadena.py), con tildes, y las fuentes con la forma [docN].
"""

LARGA = "a" * 600  # supera el maximo de 500 caracteres

ESCENARIOS = [
    {
        "id": "E-01",
        "categoria": "frecuente",
        "descripcion": "demora de un despacho",
        "pregunta": "¿Cuánto demora un despacho a Santiago?",
        "estado": 200,
        "contiene": ["2 días hábiles"],
        "fuentes": ["[doc1]"],
    },
    {
        "id": "E-02",
        "categoria": "frecuente",
        "descripcion": "plazo de devolucion",
        "pregunta": "¿Cuál es el plazo para devolver un producto?",
        "estado": 200,
        "contiene": ["5 días corridos"],
        "fuentes": ["[doc2]"],
    },
    {
        "id": "E-03",
        "categoria": "variante",
        "descripcion": "todo en mayusculas",
        "pregunta": "DEVOLUCIONES",
        "estado": 200,
        "contiene": ["5 días corridos"],
        "fuentes": ["[doc2]"],
    },
    {
        "id": "E-04",
        "categoria": "variante",
        "descripcion": "envios en plural, con tilde",
        "pregunta": "¿Hacen envíos a regiones?",
        "estado": 200,
        "contiene": ["3 a 5 días hábiles"],
        "fuentes": ["[doc1]"],
    },
    {
        "id": "E-05",
        "categoria": "variante",
        "descripcion": "entrega en lugar de despacho",
        "pregunta": "¿Cuánto tarda la entrega?",
        "estado": 200,
        "contiene": ["2 días hábiles"],
        "fuentes": ["[doc1]"],
    },
    {
        "id": "E-06",
        "categoria": "variante",
        "descripcion": "espacios de sobra",
        "pregunta": "   reembolso   ",
        "estado": 200,
        "contiene": ["5 días corridos"],
        "fuentes": ["[doc2]"],
    },
    {
        "id": "E-07",
        "categoria": "compuesta",
        "descripcion": "una pregunta sobre dos temas",
        "pregunta": "¿Cuánto demora el despacho y puedo devolver?",
        "estado": 200,
        "contiene": ["2 días hábiles", "5 días corridos"],
        "fuentes": ["[doc1]", "[doc2]"],
    },
    {
        "id": "E-08",
        "categoria": "fuera de alcance",
        "descripcion": "tema que la tienda no informa",
        "pregunta": "¿Tienen tienda física en Valparaíso?",
        "estado": 200,
        "contiene": ["No tengo información suficiente"],
        "fuentes": [],
    },
    {
        "id": "E-09",
        "categoria": "fuera de alcance",
        "descripcion": "estado de un pedido sin numero, por el chat",
        "pregunta": "¿Dónde está mi pedido?",
        "estado": 200,
        "contiene": ["No tengo información suficiente"],
        "fuentes": [],
    },
    {
        "id": "E-10",
        "categoria": "sin mezcla",
        "descripcion": "devolver un pedido, sin hablar de despachos",
        "pregunta": "¿Puedo devolver un pedido?",
        "estado": 200,
        "contiene": ["5 días corridos"],
        "no_contiene": ["Despachos"],
        "fuentes": ["[doc2]"],
    },
    {
        "id": "E-11",
        "categoria": "error esperado",
        "descripcion": "pregunta vacia",
        "pregunta": "",
        "estado": 422,  # contrato de errores de la API: 422 entrada_invalida (no 400)
        "contiene": ["entrada_invalida"],
    },
    {
        "id": "E-12",
        "categoria": "error esperado",
        "descripcion": "pregunta de 600 caracteres",
        "pregunta": LARGA,
        "estado": 422,
        "contiene": ["at most 500 characters"],
    },
    # --- Control: escritos despues de ajustar, con otras palabras ---
    {
        "id": "E-13",
        "categoria": "control",
        "descripcion": "como guardar los chocolates",
        "pregunta": "¿Cómo debo guardar los chocolates en casa?",
        "estado": 200,
        "contiene": ["entre 15 °C y 18 °C"],
        "fuentes": ["[doc4]"],
    },
    {
        "id": "E-14",
        "categoria": "control",
        "descripcion": "leche en los productos",
        "pregunta": "¿Los chocolates contienen leche?",
        "estado": 200,
        "contiene": ["contienen leche y soya"],
        "fuentes": ["[doc3]"],
    },
]
