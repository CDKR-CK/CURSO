import re
import sys

from fastapi.testclient import TestClient

from servicio import logica_02 as logica
from servicio.main_02 import app

# Consola de Windows: forzar UTF-8 para las tildes de las respuestas
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

# Una excepcion interna se convierte en un 500, como en el servicio real
cliente = TestClient(app, raise_server_exceptions=False)
PREGUNTA = "¿Cuánto demora un despacho a Santiago?"
PATRON_FUENTE = re.compile(r"^\[doc([1-9]|10)\]$")  # [doc1] a [doc10]
CLAVE_FALSA = "clave secreta abc123"


def esquema():
    return cliente.get("/openapi.json").json()


def formato_comun(r, codigo):
    """True si la respuesta de error trae el formato comun con el codigo esperado."""
    datos = r.json()
    return "detail" not in datos and datos.get("codigo") == codigo and "mensaje" in datos


def docs_navegables():
    r = cliente.get("/docs")
    if r.status_code != 200:
        return False, f"/docs responde {r.status_code}"
    return True, f"rutas documentadas: {sorted(esquema()['paths'])}"


def campos_documentados():
    esquemas = esquema()["components"]["schemas"]
    sin = [
        f"{nombre}.{campo}"
        for nombre in ("Consulta", "Respuesta", "EstadoPedido", "ErrorRespuesta", "CampoInvalido")
        for campo, datos in esquemas[nombre]["properties"].items()
        if "description" not in datos
    ]
    if sin:
        return False, f"sin descripcion: {sin}"
    return True, "todos los campos tienen descripcion"


def errores_documentados():
    # Cada endpoint declara en /docs solo los errores que puede devolver
    rutas = esquema()["paths"]
    consulta = sorted(rutas["/consulta"]["post"]["responses"])
    pedidos = sorted(rutas["/pedidos/{pedido_id}"]["get"]["responses"])
    ok = consulta == ["200", "422"] and pedidos == ["200", "404", "422"]
    return ok, f"/consulta {consulta}, /pedidos {pedidos}"


def ca_01():
    # RF-01: POST /consulta responde 200 con los campos "respuesta" y "fuentes"
    r = cliente.post("/consulta", json={"pregunta": PREGUNTA})
    ok = r.status_code == 200 and set(r.json()) == {"respuesta", "fuentes"}
    return ok, f"estado {r.status_code}, campos {sorted(r.json())}"


def ca_02():
    # RF-02: "fuentes" trae al menos un [docN] (N de 1 a 10) citado en el texto
    datos = cliente.post("/consulta", json={"pregunta": PREGUNTA}).json()
    validas = [f for f in datos["fuentes"] if PATRON_FUENTE.match(f)]
    ok = bool(validas) and all(f in datos["respuesta"] for f in validas)
    return ok, f"fuentes: {datos['fuentes']}"


def ca_03():
    # RF-01: pregunta vacia -> 422 con el formato comun y el campo "pregunta",
    # y la consulta siguiente vuelve a 200
    r_vacia = cliente.post("/consulta", json={"pregunta": ""})
    r_siguiente = cliente.post("/consulta", json={"pregunta": PREGUNTA})
    campos = [c["campo"] for c in r_vacia.json().get("campos") or []]
    ok = (
        r_vacia.status_code == 422
        and formato_comun(r_vacia, "entrada_invalida")
        and campos == ["pregunta"]
        and r_siguiente.status_code == 200
    )
    return ok, f"vacia: {r_vacia.status_code} {campos}, siguiente: {r_siguiente.status_code}"


def ca_12():
    # RNF-04: pregunta sin respaldo -> dice que no tiene informacion y sin fuentes
    datos = cliente.post(
        "/consulta", json={"pregunta": "¿Tienen tienda física en Valparaíso?"}
    ).json()
    ok = datos["fuentes"] == [] and "no tengo información" in datos["respuesta"].lower()
    return ok, f"fuentes: {datos['fuentes']}"


def rf_03():
    # RF-03 (deseable): estado de un pedido existente con datos simulados
    r = cliente.get("/pedidos/CH-1001")
    return (
        r.status_code == 200 and "tránsito" in r.json()["estado"],
        f"estado: {r.json()['estado']}",
    )


def rf_03_404():
    # Formato correcto pero inexistente -> 404 (ya no 200 con "sin informacion")
    r = cliente.get("/pedidos/CH-9999")
    ok = r.status_code == 404 and formato_comun(r, "no_encontrado")
    return ok, f"{r.status_code} {r.json()}"


def rf_03_422():
    # Formato incorrecto -> 422 con el campo pedido_id
    r = cliente.get("/pedidos/ABC")
    campos = [c["campo"] for c in r.json().get("campos") or []]
    ok = r.status_code == 422 and formato_comun(r, "entrada_invalida") and campos == ["pedido_id"]
    return ok, f"{r.status_code} {campos}"


def error_405():
    # GET a una ruta que solo acepta POST -> 405 con el formato comun
    r = cliente.get("/consulta")
    return r.status_code == 405 and formato_comun(r, "metodo_no_permitido"), f"{r.status_code}"


def error_500():
    # Excepcion interna con una clave falsa en el mensaje -> 500 generico, sin la clave
    original = logica.responder

    def falla(pregunta):
        raise RuntimeError(CLAVE_FALSA)

    logica.responder = falla
    try:
        r = cliente.post("/consulta", json={"pregunta": PREGUNTA})
    finally:
        logica.responder = original
    ok = (
        r.status_code == 500
        and formato_comun(r, "error_interno")
        and CLAVE_FALSA not in r.text
    )
    return ok, f"{r.status_code}, clave expuesta: {CLAVE_FALSA in r.text}"


COMPROBACIONES = [
    ("DOC-1", "documentacion en /docs", docs_navegables),
    ("DOC-2", "campos documentados", campos_documentados),
    ("DOC-3", "errores documentados por endpoint", errores_documentados),
    ("CA-01", "respuesta con respuesta y fuentes", ca_01),
    ("CA-02", "fuente [docN] citada en el texto", ca_02),
    ("CA-03", "pregunta vacia: 422 con formato comun y luego 200", ca_03),
    ("CA-12", "sin informacion: no inventa", ca_12),
    ("RF-03", "estado del pedido simulado CH-1001", rf_03),
    ("RF-3b", "pedido inexistente CH-9999: 404", rf_03_404),
    ("RF-3c", "pedido mal formado ABC: 422", rf_03_422),
    ("ERR-1", "metodo no permitido: 405", error_405),
    ("ERR-2", "error interno: 500 sin detalles", error_500),
]


def ejecutar(comprobaciones):
    cumplidas = 0
    for id_, descripcion, prueba in comprobaciones:
        try:
            ok, evidencia = prueba()
        except Exception as error:
            ok = False
            evidencia = f"error: {type(error).__name__}({error})"
        estado = "PASA " if ok else "FALLA"
        print(f"{estado} {id_} {descripcion} -> {evidencia}")
        cumplidas += 1 if ok else 0
    print(f"\n{cumplidas} de {len(comprobaciones)} comprobaciones cumplidas")
    return cumplidas == len(comprobaciones)


if __name__ == "__main__":
    raise SystemExit(0 if ejecutar(COMPROBACIONES) else 1)
