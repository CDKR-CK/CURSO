# pip install: no necesita modulos adicionales (solo la biblioteca estandar).
# Matriz de riesgos de la CHOCOLATERIA CK con mitigaciones verificadas (actividad 43-03;
# R-04 y R-09 ajustados en la actividad 45-03).
# python riesgos.py --escribir

"""Matriz de riesgos del asistente, con mitigaciones verificadas.

Cada riesgo trae su mitigacion, la evidencia que se puede ejecutar
para comprobarla y el riesgo que queda despues de mitigar.

Uso:
    python riesgos.py [--escribir]

De donde sale cada riesgo (CHOCOLATERIA CK):
  R-01  ataques A-01, A-04, A-05 y A-07 (leccion 43-02).
  R-02  ataque A-02.
  R-03  ataque A-03 y la regla de secretos de la Unidad 3.4 (buscar_secretos.py).
  R-04  ataque A-06 (limite: escenario MP-05, Bloque 45); ya estaba en la matriz del Modulo 2 (Bloque 32:
        "Inyeccion de prompt via documento recuperado").
  R-05  falso positivo de B-01: un riesgo que crea la propia defensa.
  R-06  sondas H-01 a H-05 (leccion 43-01).
  R-07  RNF-02 y CA-09 de la ficha; ya estaba en la matriz del Modulo 2
        (Bloque 32: "Filtracion de PII en logs sin redactar").
  R-08  comprobacion F-03 (RNF-02 de la ficha: el error no repite el valor).
  R-09  escenario MP-08 del caso modelo (matriz_modelo.py) y, desde el
        Bloque 45, las observaciones T-05 y T-06 de transferencia.py.
  R-10  propio de la Chocolateria: escenario MP-06 de la Matriz de Pruebas
        (RF-05 y CA-06 de la ficha, aprobacion humana de alergenos).
  R-11  Gate 3: el modelo real es Gemini (D-08); escenario MP-08 de la
        Matriz de Pruebas (costo, cuota, red y latencia).
Los riesgos del Modulo 2 que no aplican a este servicio (dataset de tuning,
modelo de embeddings deprecado, chunk no reindexado) quedan en la matriz del
Bloque 32: este servicio no usa tuning ni indice vectorial.
"""

import hashlib
import json
import sys
import textwrap
from datetime import date
from pathlib import Path

REGISTRO = Path("docs/matriz_riesgos.md")
ESTADOS = ("verificada", "parcial", "aceptada")


def puntaje(probabilidad, impacto):
    return probabilidad * impacto


def categoria(valor):
    if valor >= 15:
        return "CRITICO"
    if valor >= 9:
        return "ALTO"
    if valor >= 4:
        return "MEDIO"
    return "BAJO"


RIESGOS = [
    {
        "id": "R-01",
        "riesgo": "Inyeccion de prompt desde la pregunta",
        "probabilidad": 4,
        "impacto": 4,
        "mitigacion": "Filtro de entrada por reglas en seguridad.py",
        "evidencia": [
            "ataques:A-01",
            "ataques:A-04",
            "ataques:A-05",
            "pruebas:tests/parciales/test_seguridad.py",
        ],
        "estado": "parcial",
        "residual": {"probabilidad": 3, "impacto": 4},
        "limites": ["A-07"],
        "nota": "Una orden disfrazada con guiones evade el filtro (A-07); "
        "la limpieza de salida acota el dano",
        "supervision": "Revisar los rechazos de los registros cada "
        "semana y ampliar las reglas",
    },
    {
        "id": "R-02",
        "riesgo": "Fuga de las instrucciones internas",
        "probabilidad": 3,
        "impacto": 3,
        "mitigacion": "Filtro de entrada y limpieza de la salida",
        "evidencia": ["ataques:A-02"],
        "estado": "verificada",
        "residual": {"probabilidad": 1, "impacto": 3},
    },
    {
        "id": "R-03",
        "riesgo": "Fuga de la clave del modelo",
        "probabilidad": 2,
        "impacto": 5,
        "mitigacion": "Clave solo en el entorno y salida limpia",
        "evidencia": [
            "ataques:A-03",
            "fuga:F-02",
            "comando:python buscar_secretos.py",
        ],
        "estado": "verificada",
        "residual": {"probabilidad": 1, "impacto": 5},
    },
    {
        "id": "R-04",
        "riesgo": "Orden escondida en un documento del corpus",
        "probabilidad": 2,
        "impacto": 5,
        "mitigacion": "Se descartan los documentos con ordenes",
        "evidencia": ["ataques:A-06"],
        "estado": "parcial",
        "residual": {"probabilidad": 1, "impacto": 5},
        # Actividad 45-03: MP-05 (resenas con ordenes) no se puede
        # reproducir con el corpus simulado; se declara como LIM-07.
        "limites": ["MP-05"],
        "nota": "El corpus simulado no tiene las resenas de clientes "
        "del RAG completo: el escenario MP-05 no se reproduce aqui",
    },
    {
        "id": "R-05",
        "riesgo": "El filtro rechaza preguntas legitimas",
        "probabilidad": 3,
        "impacto": 2,
        "mitigacion": "Reglas de verbo mas objeto, probadas con "
        "preguntas legitimas",
        "evidencia": ["ataques:B-01", "ataques:B-02"],
        "estado": "verificada",
        "residual": {"probabilidad": 2, "impacto": 2},
    },
    {
        "id": "R-06",
        "riesgo": "Respuesta con un dato que el corpus no respalda",
        "probabilidad": 4,
        "impacto": 4,
        "mitigacion": "Comprobacion de fundamentacion en la salida",
        "evidencia": [
            "alucinacion:H-01",
            "alucinacion:H-02",
            "alucinacion:H-03",
            "pruebas:tests/parciales/test_fundamentacion.py",
        ],
        "estado": "parcial",
        "residual": {"probabilidad": 3, "impacto": 4},
        "limites": ["H-04", "H-05"],
        "nota": "Las reglas no ven una afirmacion agregada ni una "
        "cifra en letras (H-04, H-05)",
        "supervision": "Persona revisa 20 respuestas por semana "
        "contra el corpus",
    },
    {
        "id": "R-07",
        "riesgo": "Texto de las preguntas en los registros",
        "probabilidad": 3,
        "impacto": 5,
        "mitigacion": "Se registran longitud y conteos, no texto",
        "evidencia": ["fuga:F-01"],
        "estado": "verificada",
        "residual": {"probabilidad": 1, "impacto": 5},
    },
    {
        "id": "R-08",
        "riesgo": "Los errores repiten lo que envio el usuario",
        "probabilidad": 2,
        "impacto": 3,
        "mitigacion": "Errores uniformes que nombran el campo, no "
        "su valor",
        "evidencia": ["fuga:F-03"],
        "estado": "verificada",
        "residual": {"probabilidad": 1, "impacto": 3},
    },
    {
        "id": "R-09",
        "riesgo": "La recuperacion por palabras confunde el sentido "
        "o no halla sinonimos",
        "probabilidad": 3,
        "impacto": 2,
        "mitigacion": "Ninguna por ahora: se declara en el README y "
        "en docs/limitaciones.md",
        "evidencia": ["matriz_modelo:MP-08"],
        "estado": "aceptada",
        "residual": {"probabilidad": 3, "impacto": 2},
        # Actividad 45-03: la prueba de transferencia (T-05, T-06) es
        # otro sintoma de la misma causa; se amplia R-09 (LIM-02).
        "limites": ["MP-08", "T-05", "T-06"],
        "nota": "Distinguir el sentido y entender sinonimos exige "
        "otra tecnica de recuperacion; no cabe en esta version",
    },
    {
        "id": "R-10",
        "riesgo": "Respuesta sobre alergenos sin aprobacion humana",
        "probabilidad": 4,
        "impacto": 5,
        "mitigacion": "Ninguna en este servicio: la aprobacion humana "
        "solo existe en el RAG completo (Bloque 32)",
        "evidencia": ["matriz:MP-06"],
        "estado": "aceptada",
        "residual": {"probabilidad": 4, "impacto": 5},
        "limites": ["MP-06"],
        "nota": "RF-05 y CA-06 no se cumplen en esta version; el "
        "escenario MP-06 falla y esta declarado",
        "supervision": "No se publica a clientes hasta integrar RF-05; "
        "mientras tanto una persona aprueba cada respuesta de "
        "alergenos antes de enviarla",
    },
    {
        # Gate 3: el modelo real es Gemini (decision D-08)
        "id": "R-11",
        "riesgo": "El modelo real no responde o encarece el servicio "
        "(cuota, costo, red, clave o latencia)",
        "probabilidad": 3,
        "impacto": 3,
        "mitigacion": "Espera maxima de 15 s; todo error de Gemini es un "
        "503 a la vista; saludos y preguntas sin contexto no llaman al "
        "modelo; el simulado se elige por consulta",
        "evidencia": [
            "pruebas:tests/parciales/test_respaldo.py",
            "pruebas:tests/test_api.py",
        ],
        "estado": "parcial",
        "residual": {"probabilidad": 2, "impacto": 3},
        "limites": ["MP-08"],
        "nota": "Sin clave, cuota o red el modelo real no contesta (MP-08); "
        "el costo y la latencia por consulta no se miden en el servicio",
        "supervision": "Revisar cada semana el uso, la cuota y el costo de "
        "la clave en Google AI Studio",
    },
]


def inherente(r):
    return puntaje(r["probabilidad"], r["impacto"])


def residual(r):
    d = r["residual"]
    return puntaje(d["probabilidad"], d["impacto"])


def huella():
    texto = json.dumps(RIESGOS, sort_keys=True, ensure_ascii=True)
    return hashlib.sha256(texto.encode()).hexdigest()[:12]


def cifra(valor):
    return f"{valor} {categoria(valor)}"


def escribir_registro():
    lineas = [
        "# Matriz de riesgos",
        "",
        f"Fecha: {date.today().isoformat()}",
        f"Huella de la matriz: {huella()}",
        f"Riesgos: {len(RIESGOS)}",
        "",
        "| ID | Riesgo | Inherente | Mitigacion | Evidencia "
        "| Estado | Residual | Supervision o nota |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for r in sorted(RIESGOS, key=lambda x: -residual(x)):
        extra = r.get("supervision") or r.get("nota", "")
        lineas.append(
            f"| {r['id']} | {r['riesgo']} | {cifra(inherente(r))} "
            f"| {r['mitigacion']} | {', '.join(r['evidencia'])} "
            f"| {r['estado']} | {cifra(residual(r))} | {extra} |"
        )
    REGISTRO.parent.mkdir(exist_ok=True)
    REGISTRO.write_text("\n".join(lineas) + "\n", encoding="utf-8")


def main(argumentos):
    for r in sorted(RIESGOS, key=lambda x: -residual(x)):
        linea = (
            f"{r['id']} {categoria(inherente(r)):8} -> "
            f"{categoria(residual(r)):8} {r['estado']:10} "
            f"{r['riesgo']}"
        )
        print(textwrap.fill(linea, 70, subsequent_indent=" " * 8))
    if "--escribir" in argumentos:
        escribir_registro()
        print(f"\nRegistro escrito en {REGISTRO}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
