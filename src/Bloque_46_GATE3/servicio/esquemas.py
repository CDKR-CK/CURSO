from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class Consulta(BaseModel):
    # Recorta los espacios del principio y del final antes de validar: "   " queda vacia y se rechaza
    model_config = ConfigDict(str_strip_whitespace=True)

    pregunta: str = Field(
        min_length=3,    # CA-03: una pregunta vacia o de solo espacios se rechaza con 422
        max_length=500,  # RNF-01: limita el costo y el tiempo de cada consulta
        description="Pregunta del cliente, en lenguaje natural, entre 3 y 500 caracteres.",
        examples=["¿Cuánto demora un despacho a Santiago?"],
    )
    # Gate 3 (D-09): cada consulta puede elegir el modelo; otro valor -> 422
    modelo: Literal["real", "simulado"] | None = Field(
        default=None,
        description="Modelo que debe contestar: real (Gemini) o simulado. "
                    "Opcional: si no viene, se usa el de la variable MODELO.",
        examples=["simulado"],
    )


class Respuesta(BaseModel):
    respuesta: str = Field(
        description="Texto de la respuesta, con la cita de cada fuente, por ejemplo [doc1]."
    )
    fuentes: list[str] = Field(
        description="Identificadores de los documentos que la respaldan, con la forma [docN]; vacia si no hay."
    )
    modelo: str = Field(
        description="Modelo que contestó: real (Gemini) o simulado."
    )


class EstadoPedido(BaseModel):
    pedido_id: str = Field(description="Número del pedido, con formato CH-0000, por ejemplo CH-1001.")
    estado: str = Field(description="Estado del pedido según los datos simulados.")


class CampoInvalido(BaseModel):
    campo: str = Field(description="Campo que no cumple la regla.")
    problema: str = Field(description="Regla que incumple.")


class ErrorRespuesta(BaseModel):
    # RNF-02: el error no repite el valor recibido, para no copiar datos personales a los registros
    codigo: str = Field(description="Código estable del error, por ejemplo entrada_invalida.")
    mensaje: str = Field(description="Explicación legible del error.")
    campos: list[CampoInvalido] | None = Field(
        default=None, description="Detalle por campo, solo en los errores 422."
    )
