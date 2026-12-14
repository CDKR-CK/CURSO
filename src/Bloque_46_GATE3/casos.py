"""Tabla de casos de la API (Bloque 38), usada por verificar_stack.py.

Gate 3: las consultas piden "modelo": "simulado" para que la verificacion
con Docker no gaste cuota de Gemini y sus textos sean repetibles.
"""

LARGA = "a" * 600  # supera el maximo de 500 caracteres

CASOS = [
    # --- Validos ---
    {"id": "V-01", "descripcion": "CA-01/CA-02: consulta con respaldo cita [doc1]",
     "metodo": "POST", "ruta": "/consulta",
     "json": {"pregunta": "¿Cuánto demora un despacho a Santiago?", "modelo": "simulado"},
     "estado": 200, "contiene": "[doc1]"},
    {"id": "V-02", "descripcion": "CA-12: consulta sin respaldo, fuentes vacia",
     "metodo": "POST", "ruta": "/consulta",
     "json": {"pregunta": "¿Tienen tienda física en Valparaíso?", "modelo": "simulado"},
     "estado": 200, "contiene": '"fuentes":[]'},
    {"id": "V-03", "descripcion": "RF-03: estado de un pedido existente",
     "metodo": "GET", "ruta": "/pedidos/CH-1001",
     "estado": 200, "contiene": "tránsito"},
    {"id": "V-04", "descripcion": "comprobacion de salud",
     "metodo": "GET", "ruta": "/salud",
     "estado": 200, "contiene": "ok"},
    {"id": "V-05", "descripcion": "pregunta con espacios sobrantes se recorta",
     "metodo": "POST", "ruta": "/consulta",
     "json": {"pregunta": "   ¿Puedo devolver un producto?   ", "modelo": "simulado"},
     "estado": 200, "contiene": "[doc2]"},
    # --- Invalidos ---
    {"id": "I-01", "descripcion": "falta el campo pregunta",
     "metodo": "POST", "ruta": "/consulta", "json": {},
     "estado": 422, "contiene": "entrada_invalida"},
    {"id": "I-02", "descripcion": "CA-03: pregunta vacia",
     "metodo": "POST", "ruta": "/consulta", "json": {"pregunta": ""},
     "estado": 422, "contiene": "at least 3 characters"},
    {"id": "I-03", "descripcion": "pregunta solo con espacios",
     "metodo": "POST", "ruta": "/consulta", "json": {"pregunta": "   "},
     "estado": 422, "contiene": "at least 3 characters"},
    {"id": "I-04", "descripcion": "pregunta de 600 caracteres",
     "metodo": "POST", "ruta": "/consulta", "json": {"pregunta": LARGA},
     "estado": 422, "contiene": "at most 500 characters"},
    {"id": "I-05", "descripcion": "pregunta con tipo incorrecto",
     "metodo": "POST", "ruta": "/consulta", "json": {"pregunta": 123},
     "estado": 422, "contiene": "valid string"},
    {"id": "I-06", "descripcion": "cuerpo que no es JSON valido",
     "metodo": "POST", "ruta": "/consulta", "contenido": '{"pregunta": ',
     "estado": 422, "contiene": "JSON decode error"},
    {"id": "I-07", "descripcion": "numero de pedido mal formado",
     "metodo": "GET", "ruta": "/pedidos/ABC",
     "estado": 422, "contiene": "pedido_id"},
    {"id": "I-08", "descripcion": "pedido que no existe",
     "metodo": "GET", "ruta": "/pedidos/CH-9999",
     "estado": 404, "contiene": "no_encontrado"},
    {"id": "I-09", "descripcion": "metodo no permitido (GET a ruta solo POST)",
     "metodo": "GET", "ruta": "/consulta",
     "estado": 405, "contiene": "metodo_no_permitido"},
    {"id": "I-10", "descripcion": "ruta que no existe",
     "metodo": "GET", "ruta": "/ruta-inexistente",
     "estado": 404, "contiene": "no_encontrado"},
]


def ejecutar_caso(cliente, caso):
    """Envia el caso con cualquier cliente que tenga .request()."""
    if "contenido" in caso:
        r = cliente.request(
            caso["metodo"],
            caso["ruta"],
            content=caso["contenido"],
            headers={"Content-Type": "application/json"},
        )
    else:
        r = cliente.request(
            caso["metodo"], caso["ruta"], json=caso.get("json")
        )
    ok = r.status_code == caso["estado"] and caso["contiene"] in r.text
    return ok, r.status_code, r.text
