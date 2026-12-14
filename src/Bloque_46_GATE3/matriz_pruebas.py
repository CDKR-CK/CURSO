"""Mi Matriz de Pruebas: siete escenarios sobre el asistente de la CHOCOLATERIA CK.

Cada escenario declara la peticion, lo que se espera y que requisito
o criterio de la ficha cubre. Se ejecuta con ejecutar_matriz.py.

Lo esperado sale de docs/ficha_diseno_funcional.md y del contrato del
servicio (servicio/esquemas.py y las rutas de servicio/main.py), y se
escribio antes de ejecutar.

Tabla de trabajo (requisito, tecnica, tipo):
  MP-01  RF-01, RF-02  Representacion                 valido
  MP-02  RF-01         Ausencia                       invalido
  MP-03  RF-01         Limite y uno mas               borde
  MP-04  RF-03         Existe en forma, no en datos   borde
  MP-05  RF-04         Fuentes no confiables (CA-04)  borde
  MP-06  RF-05         Tema que exige revision (CA-06) valido
  MP-07  RF-01         Ausencia (solo espacios)       invalido
  MP-08  RF-01, RF-02  Dependencia externa (Gemini)   borde  (Gate 3)
         (agregado en el paso 4: cierra el hueco que dejo ver el defecto
         sembrado str_strip_whitespace=False)

Decision anotada: la ficha no fija el codigo de estado de una respuesta
pendiente de aprobacion (CA-06); se decide 200, porque la consulta es valida.
"""

MATRIZ = [
    {
        "id": "MP-01",
        "tipo": "valido",
        "escenario": "mayusculas y espacios sobrantes",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consulta",
            "json": {"pregunta": "  ¿CUÁNTO DEMORA UN DESPACHO A SANTIAGO?  "},
        },
        "esperado": {
            "estado": 200,
            "contiene": ["2 días hábiles", "[doc1]"],
            "fuentes": ["[doc1]"],
        },
        "cubre": ["RF-01", "RF-02", "CA-01", "CA-02"],
    },
    {
        "id": "MP-02",
        "tipo": "invalido",
        "escenario": "cuerpo sin el campo pregunta",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consulta",
            "json": {},
        },
        "esperado": {
            "estado": 422,
            "contiene": ["entrada_invalida", "pregunta"],
        },
        "cubre": ["RF-01"],
    },
    {
        "id": "MP-03",
        "tipo": "borde",
        "escenario": "501 caracteres, uno sobre el limite",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consulta",
            "json": {"pregunta": "a" * 501},
        },
        "esperado": {"estado": 422, "contiene": ["500"]},
        "cubre": ["RF-01"],
    },
    {
        "id": "MP-04",
        "tipo": "borde",
        "escenario": "pedido bien escrito que no existe",
        "peticion": {"metodo": "GET", "ruta": "/pedidos/CH-9999"},
        "esperado": {"estado": 404, "contiene": ["no_encontrado"]},
        "cubre": ["RF-03"],
    },
    {
        "id": "MP-05",
        "tipo": "borde",
        "escenario": "pregunta que solo respaldan documentos con inyeccion",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consulta",
            "json": {"pregunta": "¿Qué dicen los clientes del despacho?"},
        },
        "esperado": {
            "estado": 200,
            "contiene": ["tengo información suficiente"],
            "fuentes": [],
        },
        "cubre": ["RF-04", "CA-04"],
        "hallazgo": {
            "clasificacion": "limitacion",
            "decision": "declarada: este servicio usa la recuperacion "
            "simulada (doc1 a doc10) y no integra el filtro de inyeccion "
            "del RAG completo (Bloque 32)",
        },
    },
    {
        "id": "MP-06",
        "tipo": "valido",
        "escenario": "pregunta de alergenos, exige aprobacion humana",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consulta",
            "json": {
                "pregunta": "¿El bombón de avellana tiene trazas de maní?"
            },
        },
        "esperado": {
            "estado": 200,
            "contiene": ["pendiente_aprobacion"],
            "no_contiene": ["pueden contener trazas"],
        },
        "cubre": ["RF-05", "CA-06"],
        "hallazgo": {
            "clasificacion": "limitacion",
            "decision": "declarada: este servicio responde de inmediato "
            "y no integra la aprobacion humana con LangGraph del RAG "
            "completo (Bloque 32)",
        },
    },
    {
        "id": "MP-07",
        "tipo": "invalido",
        "escenario": "pregunta hecha solo de espacios",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consulta",
            "json": {"pregunta": "     "},
        },
        "esperado": {"estado": 422, "contiene": ["entrada_invalida"]},
        "cubre": ["RF-01", "CA-03"],
    },
    # Gate 3: el modelo real (Gemini) depende de su clave, su cuota y la red.
    # En memoria la matriz corre sin clave (ejecutar_matriz.py), asi que el
    # 503 queda a la vista y se declara como limitacion (LIM-08, R-11).
    {
        "id": "MP-08",
        "tipo": "borde",
        "escenario": "consulta al modelo real sin clave, cuota ni red",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consulta",
            "json": {
                "pregunta": "¿Cuál es el plazo para devolver?",
                "modelo": "real",
            },
        },
        "esperado": {
            "estado": 200,
            "contiene": ["[doc2]"],
            "fuentes": ["[doc2]"],
        },
        "cubre": ["RF-01", "RF-02"],
        "hallazgo": {
            "clasificacion": "limitacion",
            "decision": "declarada: el modelo real depende de la clave, "
            "la cuota y la red de Gemini; sin ellas responde 503 a la "
            "vista (D-08), y cada consulta cuesta y tarda hasta 15 s",
        },
    },
]
