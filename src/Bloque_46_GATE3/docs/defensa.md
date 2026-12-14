# Guion de la defensa técnica: Asistente de chat de la Chocolatería CK

Duración total: 8 minutos, más las preguntas. Se habla a 130 palabras por
minuto; la demo se hace, no se lee. Antes de cada ensayo:
`python ensayo_demo.py --respaldo`, `python medir_guion.py` y
`python verificar_gate3.py --con-docker --escribir`.

## 1. Problema (1 min)

El equipo de atención al cliente de la Chocolatería CK responde unas 80 consultas por semana sobre despachos, devoluciones, alérgenos, conservación y precios. Cada una toma cerca de 6 minutos buscando a mano en las fichas de la tienda, y la respuesta cambia según quién conteste. Construí un asistente de chat que responde con su fuente en segundos. Lo que más pesa del requisito no es la velocidad: es que no invente, porque una respuesta equivocada sobre trazas de maní puede dañar a un cliente alérgico. Si los documentos no dicen algo, responde que no tiene información. El alcance es pequeño a propósito: diez documentos de la tienda y dos pedidos simulados.

## 2. Arquitectura (2 min)

El servicio es una API con FastAPI y tres operaciones: salud, consulta y pedidos. La interfaz de chat corre en otro contenedor, solo habla con la API y nunca ve la clave; los dos arrancan con Docker compose y la interfaz espera a que la API esté sana (D-05). Una pregunta atraviesa cuatro capas: el filtro de entrada rechaza las órdenes hostiles; la recuperación busca palabras clave en los diez documentos (D-01); Gemini redacta la respuesta solo con ese contexto y cita cada documento; y la comprobación de salida descarta las cifras que los documentos no respaldan (D-04). Cada borde tiene un contrato y los errores siempre tienen la misma forma (D-03). Gemini es el modelo de la entrega: sin clave, sin cuota o sin red, el servicio responde 503 en vez de contestar con otro modelo sin avisar, y el componente de respaldo se retiró (D-08). Cada consulta puede pedir el modelo simulado, y la respuesta dice cuál contestó (D-09). Los saludos y las preguntas sin contexto no llaman al modelo, para no gastar cuota (D-10). La documentación de la API se genera ejecutando 12 ejemplos reales (D-06). En total hay 165 pruebas automáticas, que usan el modelo simulado y corren en segundos.

## 3. Riesgos y límites (2 min)

La matriz tiene 11 riesgos y quiero empezar por los más graves. R-10 es el mayor: las respuestas sobre alérgenos salen sin aprobación humana, porque esa aprobación solo existe en el RAG completo (LIM-06, D-07). Por eso el servicio no se publica a clientes: una persona aprueba cada respuesta de alérgenos. Dos más siguen altos aunque tienen mitigación. R-01, la inyección de prompt: el filtro rechaza los ataques que probé, pero una orden disfrazada con guiones lo evade (LIM-03). R-06, un dato que los documentos no respaldan: la comprobación detecta cifras ajenas, pero no una afirmación agregada (LIM-04) ni una cifra escrita en letras (LIM-05); con Gemini importa más, porque redacta con sus palabras. Para ambos hay revisión humana cada semana. El modelo real trae un riesgo nuevo, R-11: depende de la clave, la cuota y la red, y cada consulta cuesta (LIM-08). Otro riesgo quedó aceptado: la recuperación por palabras no reconoce sinónimos ni otros idiomas (LIM-01 y LIM-02), algo que descubrió la prueba de transferencia (T-05). En total son 8 limitaciones declaradas, cada una con su origen, su riesgo y lo que se decidió.

## 4. Demo (2 min)

- PASO-1 Servicio vivo
- PASO-2 Una respuesta con su fuente
- PASO-3 El estado de un pedido
- PASO-4 Un error uniforme
- PASO-5 Un ataque rechazado
- PASO-6 Una limitación a la vista
- PASO-7 Una falla honesta sin modelo

Plan B: si algo falla en vivo, se muestra `docs/demo_respaldo.md` y se sigue sin detenerse.

## 5. Cierre (1 min)

Lo que entrego funciona de punta a punta con Gemini, está probado y dice con claridad lo que no hace. Con una semana más, integraría primero la aprobación humana de alérgenos, que es el riesgo mayor, y después la recuperación por sinónimos y la brecha del filtro de entrada. Lo que no cambiaría es que el servicio falle a la vista en vez de responder con algo inventado o con otro modelo. Quedo abierto a preguntas sobre cualquier decisión: todas están en docs/decisiones.md con sus alternativas y su costo.

## Diapositivas

| N | Sección | Qué muestra |
| --- | --- | --- |
| 1 | Problema | El costo de hoy: 80 consultas a la semana y 6 minutos cada una |
| 2 | Arquitectura | Dos contenedores y las cuatro capas de una pregunta |
| 3 | Arquitectura | Las decisiones vigentes y lo que cuesta cada una |
| 4 | Riesgos y límites | R-10, R-01 y R-06 primero; las ocho limitaciones |
| 5 | Demo | Siete pasos, y el paso 2 repetido con Gemini en la interfaz |
| 6 | Cierre | Qué sigue y preguntas |
