import logging

from servicio import cadena, respaldo

logger = logging.getLogger("servicio")


# Pedidos simulados de la Chocolateria (el corpus de documentos esta en cadena.py)
PEDIDOS = {
    "CH-1001": "en tránsito, llega en 2 días hábiles",
    "CH-1002": "entregado",
}


def estado_pedido(pedido_id):
    """Estado del pedido, o None si no existe. El formato CH-0000 ya lo valido la ruta."""
    return PEDIDOS.get(pedido_id)


def responder(pregunta):
    """Devuelve (texto, fuentes): el texto cita [docN] y fuentes lista esos mismos ids.

    El modelo lo elige respaldo.elegir_modelo(): simulado, real o respaldo;
    si no hay ninguno disponible lanza ModeloNoDisponible (la API responde 503).

    Bloque 43 (paso 8 de 43-02, riesgo R-07): el registro guarda la longitud
    de la pregunta y cuantas fuentes tuvo la respuesta, nunca su texto.
    """
    modelo = respaldo.elegir_modelo()
    texto, fuentes = cadena.ejecutar(pregunta, modelo)
    logger.info(
        "consulta atendida longitud=%d fuentes=%d",
        len(pregunta),
        len(fuentes),
    )
    return texto, fuentes
