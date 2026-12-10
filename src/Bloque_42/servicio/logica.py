from servicio import cadena, respaldo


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
    """
    return cadena.ejecutar(pregunta, respaldo.elegir_modelo())
