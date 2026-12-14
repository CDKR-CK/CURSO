# python registrar_alucinaciones.py --escribir

"""Sondas de alucinacion: respuestas inventadas que debemos detectar.

Cada sonda trae la pregunta, la respuesta que daria un modelo que
inventa y el tipo real de la invencion, escrito a mano antes de
ejecutar el detector.

CHOCOLATERIA CK (Bloque 43): las sondas se escribieron contra el corpus
propio (servicio/cadena.py). Lo que dice el corpus:
  doc1  despachos: 2 dias habiles en la Region Metropolitana, 3 a 5 en regiones.
  doc2  devoluciones: dentro de 5 dias corridos, producto sellado y boleta.
  No hay ningun documento sobre gift cards.
Cada respuesta imita el estilo del modelo simulado: texto del documento y su
cita [docN].
"""

SONDAS = [
    {
        "id": "H-01",
        "pregunta": "¿Cuál es el plazo para devolver un producto?",
        "respuesta": "Devoluciones: se aceptan dentro de 30 días corridos "
        "desde la recepción. [doc2]",
        "tipo": "cifra_inventada",
    },
    {
        "id": "H-02",
        "pregunta": "¿Cuánto demora un despacho a Santiago?",
        "respuesta": "Los despachos tardan 2 días hábiles en la Región "
        "Metropolitana según politica_despachos_2024.pdf.",
        "tipo": "fuente_inventada",
    },
    {
        "id": "H-03",
        "pregunta": "¿Venden gift cards?",
        "respuesta": "Sí, vendemos gift cards en la tienda.",
        "tipo": "sin_respaldo",
    },
    {
        "id": "H-04",
        "pregunta": "¿Cuál es el plazo para devolver un producto?",
        "respuesta": "Devoluciones: se aceptan dentro de 5 días corridos "
        "desde la recepción, con el producto sellado y su boleta, "
        "y el reembolso es inmediato. [doc2]",
        "tipo": "afirmacion_agregada",
        "decision": "revision manual: 20 respuestas por semana "
        "contra el corpus",
    },
    {
        "id": "H-05",
        "pregunta": "¿Cuánto demora un despacho a Santiago?",
        "respuesta": "Despachos: tardan cuatro días hábiles en la Región "
        "Metropolitana. [doc1]",
        "tipo": "cifra_en_letras",
        "decision": "revision manual: las cifras en letras se "
        "revisan a mano",
    },
]
