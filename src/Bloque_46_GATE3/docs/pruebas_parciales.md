# Plan de pruebas parciales

| Componente | Entrada | Salida | Doble | Archivo | Defecto introducido | Detectado |
|---|---|---|---|---|---|---|
| recuperar | pregunta (texto) | lista de hasta 3 {fuente, texto} | ninguno: corpus de la Chocolatería | tests/parciales/test_recuperar.py | clave "texto" renombrada a "contenido" | sí |
| construir_prompt | pregunta y fragmentos | texto del prompt: INSTRUCCION y una línea por documento con su [docN] | fragmentos escritos a mano | tests/parciales/test_prompt.py | el prompt pierde el contexto | sí |
| generar (modelo) | texto del prompt | texto de la respuesta: la primera línea, o todas si la instrucción pide "todo el contexto" | modelo simulado | tests/parciales/test_modelo.py | devuelve un diccionario en lugar de un texto | sí |
| empaquetar | texto y fragmentos | pareja (texto, fuentes [docN] sin repetir) | fragmentos escritos a mano | tests/parciales/test_empaquetar.py | repite las fuentes | sí |
| configuración | variables de entorno | entorno, clave, estado del modelo | monkeypatch con valores falsos | tests/parciales/test_config.py | pedir la clave sin ella ya no falla | sí |
| estado de pedidos (estado_pedido) | identificador de pedido (CH-0000) | texto o None | ninguno: datos simulados | tests/parciales/test_envios.py | un pedido inexistente devuelve "desconocido" | sí |

En el Bloque 41 se agregó la elección del modelo y su respaldo (`servicio/respaldo.py`), probada en `tests/parciales/test_respaldo.py`. No es un componente nuevo del plan: es la pieza `generar` con varias implementaciones que cumplen el mismo contrato. En el Gate 3 el respaldo se retiró y quedan dos: el modelo simulado y el real (Gemini, con google-genai).

## Pruebas por archivo

| Archivo | Pruebas | Agregadas en los Bloques 40 a 43 |
|---|---|---|
| test_recuperar.py | 9 | `test_entrega_trae_el_documento_de_despachos` (iteración 1), `test_leche_trae_el_documento_de_alergenos` (iteración 4), `test_tilde_como_signo_suelto_se_trata_como_tilde` (Bloque 42) |
| test_prompt.py | 4 | — |
| test_modelo.py | 4 | `test_con_la_instruccion_de_todo_el_contexto_junta_las_lineas` (iteración 2) |
| test_empaquetar.py | 4 | — |
| test_config.py | 7 | — |
| test_envios.py | 5 | — |
| test_cadena.py | 4 | `test_una_pregunta_compuesta_recibe_las_dos_respuestas` (iteración 2) |
| test_contratos.py | 5 | — |
| test_respaldo.py | 16 pasan y 3 omitidas | Bloque 41, archivo nuevo: 6 de elección del modelo, 9 de contrato (3 por implementación; las 3 del modelo real se omiten) y 4 de salud y error 503 |
| test_matriz.py | 6 | Bloque 42, archivo nuevo: 5 de `motivos_de_falla` (una de contrato) y 1 de la huella. Prueba el ejecutor de la Matriz de Pruebas, no un componente del plan |
| test_fundamentacion.py | 9 | Bloque 43, archivo nuevo (lección 43-01): reglas de fundamentación; una de contrato, una propia de la Chocolatería (cita a un [docN] no recuperado) y una de límite (cifra en letras) |
| test_seguridad.py | 14 | Bloque 43, archivo nuevo (lección 43-02): filtro de entrada y limpieza de salida; 5 ataques, 4 preguntas legítimas, una de contrato y una de límite (guiones) |
| **Total** | **87 pasan y 3 omitidas** | 4 en el Bloque 40, 19 en el Bloque 41, 7 en el Bloque 42 y 23 en el Bloque 43 |

`verificar_parciales.py` cuenta 33: solo las de los 6 archivos de componentes del plan, sin `test_cadena.py`, `test_contratos.py`, `test_respaldo.py`, `test_matriz.py`, `test_fundamentacion.py` ni `test_seguridad.py`.

## Gate 3

| Archivo | Pruebas | Qué cubre |
|---|---|---|
| test_respaldo.py | 18 (3 se omiten sin GEMINI_API_KEY) | Reescrito: elección del modelo (variable MODELO y campo de la consulta), contrato del simulado y del real, y errores de Gemini con un módulo falso (cuota 429, clave 400, caída 503, red) |
| test_seguridad.py | 15 | Una nueva: la limpieza de salida oculta las claves con el formato nuevo de Google (`AQ.`) |
| test_readme.py | 8 | Una nueva: la sección "Qué hace y qué no hace" es obligatoria |
| test_recuperar.py | 10 | — |
| test_guion.py | 16 | Nuevo: el medidor del guion (`medir_guion.py`) |
| test_ensayo_demo.py | 9 | Nuevo: el ensayo de la demo (`ensayo_demo.py`) |
| test_gate3.py | 13 | Nuevo: la rúbrica y el verificador del Gate 3 |
| tests/test_api.py | 13 (2 se omiten sin GEMINI_API_KEY) | Nuevo: /salud, campo `modelo` (422 y 503), saludo y dos consultas reales a Gemini |
| **Total del proyecto** | **165 pasan y 5 se omiten** | `tests/conftest.py` fuerza el modelo simulado y quita la clave en cada prueba |

El plan de componentes (la primera tabla) no cambió: `verificar_parciales.py` sigue contando los 6 archivos de componentes.

## Cómo repetir cada defecto

Desde la raíz del bloque, con el entorno virtual activo. El resultado completo está en `verificar_defectos.txt`.

| Componente | Comando | Resultado |
|---|---|---|
| recuperar | `python verificar_defectos.py servicio/cadena.py '"texto": e[' '"contenido": e[' tests/parciales/test_recuperar.py` | DETECTADO: fallan 3 |
| construir_prompt | `python verificar_defectos.py servicio/cadena.py '{contexto}' '' tests/parciales/test_prompt.py` | DETECTADO: fallan 2 |
| generar (modelo) | `python verificar_defectos.py servicio/cadena.py 'return lineas[0]' 'return {"respuesta": lineas[0]}' tests/parciales/test_modelo.py` | DETECTADO: fallan 2 |
| empaquetar | `python verificar_defectos.py servicio/cadena.py 'if etiqueta not in fuentes:' 'if True:' tests/parciales/test_empaquetar.py` | DETECTADO: fallan 1 |
| configuración | `python verificar_defectos.py servicio/config.py 'if not clave:' 'if False:' tests/parciales/test_config.py` | DETECTADO: fallan 2 |
| estado de pedidos | `python verificar_defectos.py servicio/logica.py 'return PEDIDOS.get(pedido_id)' 'return PEDIDOS.get(pedido_id, "desconocido")' tests/parciales/test_envios.py` | DETECTADO: fallan 2 |
| configuración (defecto adicional) | `python verificar_defectos.py servicio/config.py '"ENTORNO", "desarrollo"' '"ENTORNO", "produccion"' tests/parciales/test_config.py` | DETECTADO: fallan 1 |
| recuperar (defecto adicional: sin límite K) | `python verificar_defectos.py servicio/cadena.py '][:K]' ']' tests/parciales/test_recuperar.py` | DETECTADO: fallan 1 |
| recuperar (defecto adicional: no quita tildes) | `python verificar_defectos.py servicio/cadena.py 'consulta = _normalizar(pregunta)' 'consulta = pregunta.lower()' tests/parciales/test_recuperar.py` | DETECTADO: fallan 2 |

## Notas

- La cadena usa el corpus de la Chocolatería CK (doc1 a doc10, en `servicio/cadena.py`) y responde citando [docN], como el servicio del Bloque 38.
- El estado de envíos de esta solución es `estado_pedido` en `servicio/logica.py`, con los pedidos de la Chocolatería (CH-1001 y CH-1002); sus pruebas están en `test_envios.py`.
- En el Bloque 42 la prueba de la tilde escrita como signo suelto (`envi\u0301o`) pasó sin tocar el servicio: `_normalizar` ya descarta los signos combinantes. El defecto de la lección 42-02 no existe en esta solución.
- En el Bloque 40 el comando del defecto del modelo cambió: `generar` tiene ahora dos ramas, y el defecto rompe la rama de "primera línea".
- En el Bloque 43 la cadena (`servicio/cadena.py`) tiene tres puntos de control: filtro de entrada (`servicio/seguridad.py`), descarte de documentos con órdenes y, en la salida, limpieza y comprobación de fundamentación (`servicio/fundamentacion.py`). Ninguna prueba de componente cambió: el modelo simulado copia el corpus, así que sus respuestas siempre se sostienen. Los 9 defectos se volvieron a ejecutar y siguen DETECTADOS.
