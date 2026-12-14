"""Configuracion del servicio, leida de las variables de entorno.

Secreto: GEMINI_API_KEY (solo se lee cuando se necesita, nunca al importar).
Configuracion: ENTORNO, MODELO y GEMINI_MODELO, con valor por omision.
"""

import os

# Modelos que se pueden pedir, por la variable MODELO o por el campo "modelo"
MODELOS = ("real", "simulado")
GEMINI_POR_OMISION = "gemini-3.5-flash-lite"


class ConfiguracionIncompleta(Exception):
    """Falta una variable de entorno obligatoria."""


def entorno():
    """Dato de configuracion: no es secreto, tiene valor por omision."""
    return os.environ.get("ENTORNO", "desarrollo")


def modelo_configurado():
    return bool(os.environ.get("GEMINI_API_KEY"))


def clave_modelo():
    """Devuelve la clave solo cuando se necesita, nunca al importar."""
    clave = os.environ.get("GEMINI_API_KEY")
    if not clave:
        raise ConfiguracionIncompleta(
            "Falta la variable de entorno GEMINI_API_KEY."
        )
    return clave


def modelo_pedido():
    """Modelo que atiende por omision: "real" (Gemini, decision D-08) o
    "simulado". Cada consulta puede pedir otro con el campo "modelo" (D-09)."""
    return os.environ.get("MODELO", "real")


def gemini_modelo():
    """Nombre del modelo de Gemini que usa el modelo real."""
    return os.environ.get("GEMINI_MODELO") or GEMINI_POR_OMISION
