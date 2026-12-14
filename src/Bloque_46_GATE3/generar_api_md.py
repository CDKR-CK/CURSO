"""Genera docs/api.md ejecutando cada ejemplo contra la aplicacion.

Uso:
    python generar_api_md.py              # escribe docs/api.md
    python generar_api_md.py --comprobar  # falla si no esta al dia
Se ejecuta desde la raiz del repositorio (la carpeta del bloque).
"""

import contextlib
import json
import os
import sys
from pathlib import Path

from fastapi.testclient import TestClient

from ejemplos_api import EJEMPLOS, SALUD_CAMPOS
from servicio.logica import PEDIDOS
from servicio.main import app

SALIDA = Path("docs/api.md")
BASE = "http://127.0.0.1:8000"
CORRECTA = "Respuesta correcta."
# Gate 3: los ejemplos se ejecutan con el modelo simulado y sin clave (sin
# red ni costo); cada ejemplo puede cambiarlo con su "entorno".
ENTORNO_BASE = {"MODELO": "simulado", "GEMINI_API_KEY": None}


def regla(esquema):
    """Resume las restricciones de un campo en una frase corta."""
    partes = []
    if "minLength" in esquema and "maxLength" in esquema:
        minimo, maximo = esquema["minLength"], esquema["maxLength"]
        partes.append(f"{minimo} a {maximo} caracteres")
    if "pattern" in esquema:
        partes.append(f"formato `{esquema['pattern']}`")
    return ", ".join(partes) or "sin restriccion"


def esquema_de(spec, ref):
    return spec["components"]["schemas"][ref.rsplit("/", 1)[1]]


def curl(ej):
    orden = f"curl -s {BASE}{ej['ruta']}"
    if "json" in ej:
        cuerpo = json.dumps(ej["json"], ensure_ascii=False)
        orden = (
            f"curl -s -X {ej['metodo']} {BASE}{ej['ruta']} \\\n"
            '  -H "Content-Type: application/json" \\\n'
            f"  -d '{cuerpo}'"
        )
    return orden


@contextlib.contextmanager
def con_entorno(entorno):
    """Fija variables de entorno y las restaura al salir."""
    antes = {n: os.environ.get(n) for n in entorno}
    for nombre, valor in entorno.items():
        if valor is None:
            os.environ.pop(nombre, None)
        else:
            os.environ[nombre] = valor
    try:
        yield
    finally:
        for nombre, valor in antes.items():
            if valor is None:
                os.environ.pop(nombre, None)
            else:
                os.environ[nombre] = valor


def condicion(ej):
    """Frase que dice con que variables se obtiene el ejemplo."""
    partes = [
        f"sin `{n}`" if v is None else f"con `{n}={v}`"
        for n, v in ej.get("entorno", {}).items()
    ]
    if not partes:
        return None
    unidas = " y ".join(partes)
    return f"Se obtiene arrancando el servicio {unidas}."


def python_de(ej):
    """El mismo ejemplo como una linea de Python (sin comillas dobles
    dentro, para que funcione tambien en Windows PowerShell)."""
    url = f"{BASE}{ej['ruta']}"
    if "json" in ej:
        llamada = f"httpx2.post('{url}', json={ej['json']!r})"
    else:
        llamada = f"httpx2.get('{url}')"
    return (
        'python -c "import httpx2; '
        f'r = {llamada}; print(r.status_code, r.json())"'
    )


def datos_extra(ruta):
    """Tablas que el contrato no tiene y quien usa la API necesita."""
    if ruta == "/salud":
        lineas = ["**Campos de la respuesta**", ""]
        lineas.append("| Campo | Significado |")
        lineas.append("|-------|-------------|")
        for nombre, texto in SALUD_CAMPOS.items():
            lineas.append(f"| `{nombre}` | {texto} |")
        return lineas + [""]
    if ruta.startswith("/pedidos/"):
        lineas = ["**Pedidos que existen (datos simulados)**", ""]
        lineas += ["| Pedido | Estado |", "|--------|--------|"]
        for pedido, estado in PEDIDOS.items():
            lineas.append(f"| `{pedido}` | {estado} |")
        return lineas + ["", "Cualquier otro pedido da 404.", ""]
    return []


def ejecutar(cliente, ej):
    with con_entorno({**ENTORNO_BASE, **ej.get("entorno", {})}):
        r = cliente.request(
            ej["metodo"], ej["ruta"], json=ej.get("json")
        )
    return r.status_code, r.json()


def ruta_de(ejemplo_ruta):
    """/pedidos/CH-1001 se documenta bajo /pedidos/{pedido_id}."""
    if ejemplo_ruta.startswith("/pedidos/"):
        return "/pedidos/{pedido_id}"
    return ejemplo_ruta


def seccion_ejemplo(cliente, ej):
    estado, cuerpo = ejecutar(cliente, ej)
    texto = json.dumps(cuerpo, ensure_ascii=False, indent=2)
    lineas = [f"#### {ej['id']}. {ej['titulo']}", ""]
    frase = condicion(ej)
    if frase:
        lineas += [frase, ""]
    return lineas + [
        "```",
        curl(ej),
        "```",
        "",
        "En Windows PowerShell, o si prefieres Python:",
        "",
        "```",
        python_de(ej),
        "```",
        "",
        f"Respuesta: estado **{estado}**.",
        "",
        "```json",
        texto,
        "```",
        "",
    ]


def seccion_operacion(cliente, spec, metodo, ruta, op):
    titulo = f"## {metodo.upper()} {ruta}"
    lineas = [titulo, "", op["summary"] + ".", ""]
    if op.get("description"):
        lineas += [op["description"], ""]
    for p in op.get("parameters", []):
        lineas += [
            "**Parametro de ruta**",
            "",
            "| Nombre | Regla | Descripcion |",
            "|--------|-------|-------------|",
            f"| `{p['name']}` | {regla(p['schema'])} | "
            f"{p['description']} |",
            "",
        ]
    if "requestBody" in op:
        ref = op["requestBody"]["content"]["application/json"]
        campos = esquema_de(spec, ref["schema"]["$ref"])["properties"]
        lineas += [
            "**Cuerpo (JSON)**",
            "",
            "| Campo | Regla | Descripcion |",
            "|-------|-------|-------------|",
        ]
        for nombre, e in campos.items():
            lineas.append(
                f"| `{nombre}` | {regla(e)} | {e['description']} |"
            )
        lineas.append("")
    lineas += ["**Respuestas**", "", "| Estado | Significado |"]
    lineas.append("|--------|-------------|")
    for codigo, r in op["responses"].items():
        texto = CORRECTA if codigo == "200" else r["description"]
        lineas.append(f"| {codigo} | {texto} |")
    lineas += [""] + datos_extra(ruta) + ["**Ejemplos**", ""]
    for ej in EJEMPLOS:
        es_esta = ej["metodo"] == metodo.upper()
        if es_esta and ruta_de(ej["ruta"]) == ruta:
            lineas += seccion_ejemplo(cliente, ej)
    return lineas


def seccion_errores(spec):
    campos = esquema_de(spec, "#/components/schemas/ErrorRespuesta")
    lineas = [
        "## Formato de los errores",
        "",
        "Todos los errores tienen la misma forma:",
        "",
        "| Campo | Descripcion |",
        "|-------|-------------|",
    ]
    for nombre, e in campos["properties"].items():
        lineas.append(f"| `{nombre}` | {e['description']} |")
    return lineas + [""]


def sin_ejemplos(spec):
    """Operaciones del servicio que ningun ejemplo ilustra."""
    cubiertas = {
        (ej["metodo"], ruta_de(ej["ruta"])) for ej in EJEMPLOS
    }
    return [
        f"{metodo.upper()} {ruta}"
        for ruta, metodos in spec["paths"].items()
        for metodo in metodos
        if (metodo.upper(), ruta) not in cubiertas
    ]


def documento():
    cliente = TestClient(app, raise_server_exceptions=False)
    spec = app.openapi()
    lineas = [
        "# Referencia de la API",
        "",
        "Generado por `generar_api_md.py`: cada respuesta es la que "
        "el servicio devuelve. No se edita a mano.",
        "",
        f"Direccion base: {BASE}",
        "",
    ]
    for ruta, metodos in spec["paths"].items():
        for metodo, op in metodos.items():
            lineas += seccion_operacion(
                cliente, spec, metodo, ruta, op
            )
    lineas += seccion_errores(spec)
    return "\n".join(lineas)


def main(argumentos):
    faltan = sin_ejemplos(app.openapi())
    if faltan:
        print("sin ejemplos: " + ", ".join(faltan))
        return 1
    texto = documento()
    if "--comprobar" in argumentos:
        actual = SALIDA.read_text(encoding="utf-8")
        if actual != texto:
            print(f"{SALIDA.as_posix()} esta desactualizado: "
                  "ejecuta python generar_api_md.py")
            return 1
        print(f"{SALIDA.as_posix()} esta al dia con el servicio")
        return 0
    SALIDA.write_text(texto, encoding="utf-8")
    print(f"escrito {SALIDA.as_posix()}: {len(EJEMPLOS)} ejemplos ejecutados")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
