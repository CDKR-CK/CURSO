"""Eleccion del modelo que atiende y cliente real de Gemini (CHOCOLATERIA CK).

Dos modelos cumplen el mismo contrato, generar(prompt) -> texto:
- ModeloReal: Gemini (GEMINI_MODELO, por omision gemini-3.5-flash-lite).
- ModeloSimulado (cadena.py): sin red ni costo, para pruebas y demos.

El nombre del archivo se conserva por historia: aqui vivio el componente de
respaldo, que se retiro en el Gate 3 al cumplirse su condicion de retiro
(docs/respaldos.md). Si el modelo real no puede responder, el servicio falla
a la vista con un 503 y nunca contesta con otro modelo sin avisar (D-08).
"""

from servicio import config
from servicio.cadena import SIN_INFORMACION, ModeloSimulado, lineas_de_contexto

# El cliente de Gemini esta integrado y probado (Gate 3).
CLIENTE_INTEGRADO = True

# Tiempo maximo de espera de una respuesta de Gemini, en milisegundos
TIEMPO_MAXIMO_MS = 15_000

# Codigo HTTP de Gemini -> motivo que se muestra (nunca incluye la clave)
MOTIVOS_HTTP = {
    400: "Gemini rechazo la peticion o la clave no es valida",
    401: "la clave de Gemini no es valida",
    403: "la clave de Gemini no tiene permiso",
    404: "el modelo de Gemini no existe",
    429: "se agoto la cuota de Gemini",
}


class ModeloNoDisponible(Exception):
    """El modelo pedido no puede responder ahora."""


class ModeloReal:
    """Cliente de Gemini con la biblioteca google-genai."""

    nombre = "real"

    @staticmethod
    def motivo_no_disponible():
        """Devuelve por que no se puede usar, o None si se puede."""
        if not config.modelo_configurado():
            return "falta GEMINI_API_KEY"
        if not CLIENTE_INTEGRADO:
            return "el cliente de Gemini aun no esta integrado"
        return None

    def generar(self, prompt):
        motivo = self.motivo_no_disponible()
        if motivo:
            raise ModeloNoDisponible(motivo)
        # Sin contexto no hay nada que redactar: no se gasta una llamada (D-10)
        if not lineas_de_contexto(prompt):
            return SIN_INFORMACION
        # Import aqui: las pruebas con el modelo simulado no lo cargan
        from google import genai
        from google.genai import errors, types

        try:
            cliente = genai.Client(
                api_key=config.clave_modelo(),
                http_options=types.HttpOptions(timeout=TIEMPO_MAXIMO_MS),
            )
            respuesta = cliente.models.generate_content(
                model=config.gemini_modelo(),
                contents=prompt,
                config=types.GenerateContentConfig(temperature=0),
            )
        except errors.APIError as error:
            codigo = error.code or 0
            texto = MOTIVOS_HTTP.get(codigo, "Gemini no esta disponible")
            raise ModeloNoDisponible(f"{texto} ({codigo})") from None
        except Exception as error:
            # Red caida, tiempo agotado, DNS...: solo el tipo, nunca el detalle
            raise ModeloNoDisponible(
                f"no se pudo contactar a Gemini ({type(error).__name__})"
            ) from None
        texto = (respuesta.text or "").strip()
        return texto or SIN_INFORMACION


def elegir_modelo(pedido=None):
    """Devuelve el modelo que atiende, o falla a la vista.

    pedido: el campo "modelo" de la consulta ("real" o "simulado"); si no
    viene, manda la variable MODELO (por omision "real").
    """
    eleccion = pedido or config.modelo_pedido()
    if eleccion not in config.MODELOS:
        raise ModeloNoDisponible(
            f"MODELO debe ser real o simulado y vale {eleccion}"
        )
    if eleccion == "simulado":
        return ModeloSimulado()
    motivo = ModeloReal.motivo_no_disponible()
    if motivo:
        raise ModeloNoDisponible(motivo)
    return ModeloReal()
