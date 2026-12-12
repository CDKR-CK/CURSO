"""Ejemplos que ilustran la API de la CHOCOLATERIA CK. Se ejecutan al
generar docs/api.md.

Cada ejemplo es una peticion real: la respuesta que aparece en la
documentacion es la que el servicio devuelve, no una que se escribio
a mano.
"""

EJEMPLOS = [
    {
        "id": "E-01",
        "titulo": "El servicio esta listo",
        "metodo": "GET",
        "ruta": "/salud",
    },
    {
        "id": "E-02",
        "titulo": "Una pregunta que los documentos responden",
        "metodo": "POST",
        "ruta": "/consulta",
        "json": {"pregunta": "¿Cuál es el plazo para devolver?"},
    },
    {
        "id": "E-03",
        "titulo": "Una pregunta que los documentos no cubren",
        "metodo": "POST",
        "ruta": "/consulta",
        "json": {"pregunta": "¿Venden gift cards?"},
    },
    {
        "id": "E-04",
        "titulo": "Falta el campo pregunta",
        "metodo": "POST",
        "ruta": "/consulta",
        "json": {"question": "plazo para devolver"},
    },
    {
        "id": "E-05",
        "titulo": "Un pedido que existe",
        "metodo": "GET",
        "ruta": "/pedidos/CH-1001",
    },
    {
        "id": "E-06",
        "titulo": "Un pedido que no existe",
        "metodo": "GET",
        "ruta": "/pedidos/CH-9999",
    },
    {
        "id": "E-07",
        "titulo": "Un numero de pedido mal formado",
        "metodo": "GET",
        "ruta": "/pedidos/1001",
    },
    # Prueba de transferencia (45-02, T-04): el 503 se documenta con
    # ejemplos que se obtienen con variables de entorno.
    {
        "id": "E-08",
        "titulo": "El servicio pide un modelo que no esta disponible",
        "metodo": "GET",
        "ruta": "/salud",
        "entorno": {"MODELO": "real", "GEMINI_API_KEY": None},
    },
    {
        "id": "E-09",
        "titulo": "Una consulta cuando el modelo no esta disponible",
        "metodo": "POST",
        "ruta": "/consulta",
        "json": {"pregunta": "¿Cuál es el plazo para devolver?"},
        "entorno": {"MODELO": "real", "GEMINI_API_KEY": None},
    },
]

# Que significa cada campo de la respuesta de /salud (45-02, T-02).
SALUD_CAMPOS = {
    "estado": "ok si hay un modelo que pueda responder; error si no.",
    "modelo_activo": "Modelo que atiende ahora: simulado, real o "
    "respaldo. Con estado error, ninguno.",
    "entorno": "Valor de ENTORNO: desarrollo o produccion.",
    "modelo": "configurado si hay GEMINI_API_KEY; sin clave si no.",
    "motivo": "Solo con estado error: por que no hay modelo.",
}
