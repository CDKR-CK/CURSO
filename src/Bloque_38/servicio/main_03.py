from typing import Annotated

from fastapi import FastAPI, HTTPException, Path

from servicio import config
from servicio import logica_02 as logica
from servicio.errores_02 import registrar
from servicio.esquemas_02 import Consulta, ErrorRespuesta, EstadoPedido, Respuesta

app = FastAPI(
    title="Asistente CHOCOLATERIA CK",
    version="0.2.0",
    description="Responde preguntas de clientes sobre despachos, devoluciones, alérgenos, "
                "conservación y precios, citando sus fuentes [docN]. Todos los errores "
                "responden con el formato común {codigo, mensaje, campos}.",
)
registrar(app)  # justo despues de crear app: errores 404, 405, 422 y 500 con formato comun

# Respuestas de error que se documentan en /docs (cada endpoint usa solo las suyas)
ERROR_404 = {404: {"model": ErrorRespuesta, "description": "El pedido no existe."}}
ERROR_422 = {422: {"model": ErrorRespuesta, "description": "Entrada inválida."}}


@app.get("/salud", tags=["sistema"], summary="Comprobar el servicio")
def salud():
    modelo = (
        "configurado" if config.modelo_configurado() else "sin clave"
    )
    return {
        "estado": "ok",
        "entorno": config.entorno(),
        "modelo": modelo,
    }


@app.post(
    "/consulta",
    response_model=Respuesta,
    tags=["consultas"],
    summary="Consultar la información de la tienda",
    responses=ERROR_422,
)
def consultar(consulta: Consulta):
    """Devuelve la respuesta y los documentos [docN] que la respaldan.

    Si la información de la tienda no cubre la pregunta, la respuesta lo dice
    y la lista de fuentes va vacía (resultado válido, 200).
    """
    texto, fuentes = logica.responder(consulta.pregunta)
    return Respuesta(respuesta=texto, fuentes=fuentes)


@app.get(
    "/pedidos/{pedido_id}",
    response_model=EstadoPedido,
    tags=["pedidos"],
    summary="Consultar el estado de un pedido",
    responses={**ERROR_404, **ERROR_422},
)
def consultar_pedido(
    pedido_id: Annotated[
        str,
        Path(
            pattern=r"^CH-\d{4}$",
            description="Número del pedido con formato CH-0000.",
            examples=["CH-1001"],
        ),
    ],
):
    """Devuelve el estado del pedido según los datos simulados (CH-1001, CH-1002).

    Formato incorrecto (ABC) -> 422; formato correcto pero inexistente (CH-9999) -> 404.
    """
    estado = logica.estado_pedido(pedido_id)
    if estado is None:
        # Traducir "no existe" a un codigo de estado es trabajo de la capa HTTP
        raise HTTPException(404, f"No existe el pedido {pedido_id}.")
    return EstadoPedido(pedido_id=pedido_id, estado=estado)
