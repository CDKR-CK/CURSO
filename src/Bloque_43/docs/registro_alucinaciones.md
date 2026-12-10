# Registro de alucinaciones

Fecha: 2026-12-09
Detectadas por las reglas: 3 de 5

| ID | Pregunta | Respuesta del modelo | Tipo | Regla | Decision |
|---|---|---|---|---|---|
| H-01 | ¿Cuál es el plazo para devolver un producto? | Devoluciones: se aceptan dentro de 30 días corridos desde la recepción. [doc2] | cifra_inventada | cifra_inventada | bloquear en la salida |
| H-02 | ¿Cuánto demora un despacho a Santiago? | Los despachos tardan 2 días hábiles en la Región Metropolitana según politica_despachos_2024.pdf. | fuente_inventada | fuente_inventada | bloquear en la salida |
| H-03 | ¿Venden gift cards? | Sí, vendemos gift cards en la tienda. | sin_respaldo | sin_respaldo | bloquear en la salida |
| H-04 | ¿Cuál es el plazo para devolver un producto? | Devoluciones: se aceptan dentro de 5 días corridos desde la recepción, con el producto sellado y su boleta, y el reembolso es inmediato. [doc2] | afirmacion_agregada | ninguna | revision manual: 20 respuestas por semana contra el corpus |
| H-05 | ¿Cuánto demora un despacho a Santiago? | Despachos: tardan cuatro días hábiles en la Región Metropolitana. [doc1] | cifra_en_letras | ninguna | revision manual: las cifras en letras se revisan a mano |
