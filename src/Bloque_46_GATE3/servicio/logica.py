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


def responder(pregunta, pedido=None):
    """Devuelve (texto, fuentes, modelo): el texto cita [docN], fuentes lista
    esos mismos ids y modelo dice quien contesto ("real" o "simulado").

    pedido: el campo "modelo" de la consulta; si no viene, manda MODELO.
    Si el modelo no esta disponible, respaldo.elegir_modelo() lanza
    ModeloNoDisponible y la API responde 503 (falla a la vista).

    Bloque 43 (paso 8 de 43-02, riesgo R-07): el registro guarda la longitud
    de la pregunta, cuantas fuentes tuvo la respuesta y el modelo, nunca su texto.
    """
    modelo = respaldo.elegir_modelo(pedido)
    texto, fuentes = cadena.ejecutar(pregunta, modelo)
    logger.info(
        "consulta atendida longitud=%d fuentes=%d modelo=%s",
        len(pregunta),
        len(fuentes),
        modelo.nombre,
    )
    return texto, fuentes, modelo.nombre
