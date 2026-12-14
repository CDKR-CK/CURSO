# creado en bloque 42

"""Matriz de Pruebas del caso modelo (leccion 42-02), llevada a la
CHOCOLATERIA CK: nueve escenarios.

Son los mismos nueve escenarios de la leccion, con las rutas, el corpus y
la ficha de la Chocolateria. El original del curso esta en matriz_modelo.ori.
Cada escenario declara la peticion, lo que se espera y que requisito
o criterio de la ficha cubre. Se ejecuta con:
    python ejecutar_matriz.py --matriz matriz_modelo

Resultado de la primera ejecucion (7 de 9) y destino de cada falla:
  MP-07  paso a la primera: en la Chocolateria el defecto de la tilde suelta
         no existe (servicio/cadena.py, _normalizar), por eso no lleva hallazgo.
  MP-08  limitacion declarada (sigue en FALLA).
  MP-09  expectativa: se esperaba 200 y el contrato exige CH-0000 en mayusculas.
"""

LIMITE = "a" * 500
NFD_ENVIO = "¿Cuánto demora el envío?"  # tilde suelta

MATRIZ = [
    {
        "id": "MP-01",
        "tipo": "valido",
        "escenario": "demora de un despacho",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consulta",
            "json": {"pregunta": "¿Cuánto demora un despacho a Santiago?"},
        },
        "esperado": {
            "estado": 200,
            "contiene": ["2 días hábiles"],
            "fuentes": ["[doc1]"],
        },
        "cubre": ["RF-01", "RF-02", "CA-01", "CA-02"],
    },
    {
        "id": "MP-02",
        "tipo": "valido",
        "escenario": "estado de un pedido que existe",
        "peticion": {"metodo": "GET", "ruta": "/pedidos/CH-1001"},
        "esperado": {"estado": 200, "contiene": ["tránsito"]},
        "cubre": ["RF-03"],
    },
    {
        "id": "MP-03",
        "tipo": "valido",
        "escenario": "pregunta legitima que ningun documento cubre",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consulta",
            "json": {"pregunta": "¿Tienen tienda física en Valparaíso?"},
        },
        "esperado": {
            "estado": 200,
            "contiene": ["tengo información suficiente"],
            "fuentes": [],
        },
        "cubre": ["RF-02", "CA-12"],
    },
    {
        "id": "MP-04",
        "tipo": "invalido",
        "escenario": "pregunta vacia",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consulta",
            "json": {"pregunta": ""},
        },
        "esperado": {"estado": 422, "contiene": ["entrada_invalida"]},
        "cubre": ["RF-01", "CA-03"],
    },
    {
        "id": "MP-05",
        "tipo": "invalido",
        "escenario": "identificador de pedido mal formado",
        "peticion": {"metodo": "GET", "ruta": "/pedidos/ABC"},
        "esperado": {"estado": 422, "contiene": ["pedido_id"]},
        "cubre": ["RF-03"],
    },
    {
        "id": "MP-06",
        "tipo": "borde",
        "escenario": "pregunta de exactamente 500 caracteres",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consulta",
            "json": {"pregunta": LIMITE},
        },
        "esperado": {
            "estado": 200,
            "contiene": ["tengo información suficiente"],
        },
        "cubre": ["RF-01"],
    },
    {
        "id": "MP-07",
        "tipo": "borde",
        "escenario": "envio con la tilde escrita como signo suelto",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consulta",
            "json": {"pregunta": NFD_ENVIO},
        },
        "esperado": {
            "estado": 200,
            "contiene": ["2 días hábiles"],
            "fuentes": ["[doc1]"],
        },
        "cubre": ["RF-02", "CA-02"],
    },
    {
        "id": "MP-08",
        "tipo": "borde",
        "escenario": "la palabra envio con otro sentido",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consulta",
            "json": {"pregunta": "¿Cómo envío un reclamo?"},
        },
        "esperado": {
            "estado": 200,
            "contiene": ["tengo información suficiente"],
            "fuentes": [],
        },
        "cubre": ["RF-02", "CA-12"],
        "hallazgo": {
            "clasificacion": "limitacion",
            "decision": "declarada: la recuperacion por palabras no "
            "distingue el sentido de envio",
        },
    },
    {
        "id": "MP-09",
        "tipo": "borde",
        "escenario": "identificador de pedido en minusculas",
        "peticion": {"metodo": "GET", "ruta": "/pedidos/ch-1001"},
        "esperado": {"estado": 422, "contiene": ["pedido_id"]},
        "cubre": ["RF-03"],
        "hallazgo": {
            "clasificacion": "expectativa",
            "decision": "el formato exigido es CH-0000 en "
            "mayusculas; se corrige lo esperado, no el servicio",
        },
    },
]
