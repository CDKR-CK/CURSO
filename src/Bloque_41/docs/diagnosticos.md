# Diagnósticos de integración

Una nota por cada fallo de integración, con cinco campos: síntoma, dónde se rompió, causa, arreglo y qué lo evita.

| Fallo | Bloque | Origen | Resumen |
|---|---|---|---|
| 1 | 39 | componente | `recuperar` entregó "contenido" en lugar de "texto" |
| 2 | 40 | configuración (palabras clave) | "entrega" no encontraba el documento de despachos |
| 3 | 40 | configuración (prompt) | la pregunta compuesta recibía una sola respuesta |
| 4 | 40 | escenario | la pregunta vacía se esperaba con 400 y el contrato dice 422 |

Evidencia: `diagnostico.txt` (salida de `diagnostico.py` y de la API) y `ejecutar_escenarios.txt`.

---

## Fallo 1: 500 al consultar el manual (Bloque 39)

- **Síntoma:** la interfaz y la API responden 500 `error_interno`.
- **Dónde se rompió:** `recuperar` entregó "contenido" en lugar de "texto".
- **Causa:** renombre de un campo sin actualizar el contrato.
- **Arreglo:** `recuperar` vuelve a devolver "texto".
- **Qué lo evita:** `exigir()` en la frontera y `test_contratos.py`.

## Fallo 2: "¿Cuánto tarda la entrega?" no responde (Bloque 40, escenario E-05)

- **Síntoma:** 200 con "No tengo información suficiente…" y `fuentes []`; se esperaba "2 días hábiles" y `[doc1]`.
- **Dónde se rompió:** `recuperar` devolvió 0 documentos (`python diagnostico.py "¿Cuánto tarda la entrega?"`). Los cuatro pasos dicen "ok": no hay contrato roto.
- **Causa:** configuración. "entrega" no estaba entre las palabras clave del documento de despachos (doc1).
- **Arreglo:** agregar "entrega" a las palabras de doc1 (bitácora, iteración 1).
- **Qué lo evita:** `test_entrega_trae_el_documento_de_despachos` y el escenario E-05.

## Fallo 3: la pregunta compuesta recibe solo la mitad (Bloque 40, escenario E-07)

- **Síntoma:** "¿Cuánto demora el despacho y puedo devolver?" respondía solo lo de despachos; faltaba "5 días corridos".
- **Dónde se rompió:** `recuperar` entregó los 2 documentos, pero `generar` devolvió solo la primera línea.
- **Causa:** configuración del prompt. `INSTRUCCION` no pedía usar todo el contexto.
- **Arreglo:** `INSTRUCCION` pide "todo el contexto" (bitácora, iteración 2).
- **Qué lo evita:** `test_una_pregunta_compuesta_recibe_las_dos_respuestas` y el escenario E-07.

## Fallo 4: la pregunta vacía responde 422 y no 400 (Bloque 40, escenario E-11)

- **Síntoma:** el escenario esperaba 400 y la API respondió 422.
- **Dónde se rompió:** en ninguna parte del sistema: la API respondió `422 {"codigo":"entrada_invalida", ...}`, que es su contrato de errores de validación.
- **Causa:** escenario. La expectativa se escribió por intuición y no según el contrato.
- **Arreglo:** el escenario E-11 espera 422. El sistema no se tocó.
- **Qué lo evita:** consultar el contrato de la API antes de escribir el estado esperado.
