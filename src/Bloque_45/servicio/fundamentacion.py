"""Comprueba que una respuesta se apoya en los fragmentos recuperados.

Son reglas mecanicas: ven cifras en digitos, nombres de documento y
respuestas sin ningun fragmento. No ven una afirmacion agregada sin
cifras ni una cifra escrita con letras.

CHOCOLATERIA CK (Bloque 43): las fuentes del corpus se llaman doc1 a doc10
y la respuesta las cita como [docN]. Por eso DOCUMENTOS reconoce tanto un
nombre de archivo (politica_2024.pdf) como una cita docN: asi el numero
de la cita no cuenta como cifra, y una cita a un docN que no se recupero
es una fuente inventada.
"""

import re

CIFRAS = re.compile(r"\d+")
DOCUMENTOS = re.compile(
    r"\bdoc\d+\b|[\w\-]+\.(?:pdf|docx?|txt|md)", re.I
)


def problemas_de_respaldo(respuesta, fragmentos, sin_informacion):
    """Devuelve (codigo, detalle) por problema; vacia si cuadra."""
    problemas = []
    if not fragmentos and respuesta != sin_informacion:
        problemas.append(
            ("sin_respaldo", "responde sin ningun fragmento")
        )
    apoyo = " ".join(f["texto"] for f in fragmentos)
    cifras_apoyo = set(CIFRAS.findall(apoyo))
    sin_nombres = DOCUMENTOS.sub("", respuesta)
    for cifra in dict.fromkeys(CIFRAS.findall(sin_nombres)):
        if cifra not in cifras_apoyo:
            problemas.append(
                ("cifra_inventada", f"{cifra} no esta en el apoyo")
            )
    fuentes = {f["fuente"] for f in fragmentos}
    for nombre in dict.fromkeys(DOCUMENTOS.findall(respuesta)):
        if nombre not in fuentes:
            problemas.append(
                ("fuente_inventada", f"{nombre} no se recupero")
            )
    return problemas
