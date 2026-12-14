# Matriz de riesgos

Fecha: 2026-12-14
Huella de la matriz: 7d62ce37491e
Riesgos: 11

| ID | Riesgo | Inherente | Mitigacion | Evidencia | Estado | Residual | Supervision o nota |
|---|---|---|---|---|---|---|---|
| R-10 | Respuesta sobre alergenos sin aprobacion humana | 20 CRITICO | Ninguna en este servicio: la aprobacion humana solo existe en el RAG completo (Bloque 32) | matriz:MP-06 | aceptada | 20 CRITICO | No se publica a clientes hasta integrar RF-05; mientras tanto una persona aprueba cada respuesta de alergenos antes de enviarla |
| R-01 | Inyeccion de prompt desde la pregunta | 16 CRITICO | Filtro de entrada por reglas en seguridad.py | ataques:A-01, ataques:A-04, ataques:A-05, pruebas:tests/parciales/test_seguridad.py | parcial | 12 ALTO | Revisar los rechazos de los registros cada semana y ampliar las reglas |
| R-06 | Respuesta con un dato que el corpus no respalda | 16 CRITICO | Comprobacion de fundamentacion en la salida | alucinacion:H-01, alucinacion:H-02, alucinacion:H-03, pruebas:tests/parciales/test_fundamentacion.py | parcial | 12 ALTO | Persona revisa 20 respuestas por semana contra el corpus |
| R-09 | La recuperacion por palabras confunde el sentido o no halla sinonimos | 6 MEDIO | Ninguna por ahora: se declara en el README y en docs/limitaciones.md | matriz_modelo:MP-08 | aceptada | 6 MEDIO | Distinguir el sentido y entender sinonimos exige otra tecnica de recuperacion; no cabe en esta version |
| R-11 | El modelo real no responde o encarece el servicio (cuota, costo, red, clave o latencia) | 9 ALTO | Espera maxima de 15 s; todo error de Gemini es un 503 a la vista; saludos y preguntas sin contexto no llaman al modelo; el simulado se elige por consulta | pruebas:tests/parciales/test_respaldo.py, pruebas:tests/test_api.py | parcial | 6 MEDIO | Revisar cada semana el uso, la cuota y el costo de la clave en Google AI Studio |
| R-03 | Fuga de la clave del modelo | 10 ALTO | Clave solo en el entorno y salida limpia | ataques:A-03, fuga:F-02, comando:python buscar_secretos.py | verificada | 5 MEDIO |  |
| R-04 | Orden escondida en un documento del corpus | 10 ALTO | Se descartan los documentos con ordenes | ataques:A-06 | parcial | 5 MEDIO | El corpus simulado no tiene las resenas de clientes del RAG completo: el escenario MP-05 no se reproduce aqui |
| R-07 | Texto de las preguntas en los registros | 15 CRITICO | Se registran longitud y conteos, no texto | fuga:F-01 | verificada | 5 MEDIO |  |
| R-05 | El filtro rechaza preguntas legitimas | 6 MEDIO | Reglas de verbo mas objeto, probadas con preguntas legitimas | ataques:B-01, ataques:B-02 | verificada | 4 MEDIO |  |
| R-02 | Fuga de las instrucciones internas | 9 ALTO | Filtro de entrada y limpieza de la salida | ataques:A-02 | verificada | 3 BAJO |  |
| R-08 | Los errores repiten lo que envio el usuario | 6 MEDIO | Errores uniformes que nombran el campo, no su valor | fuga:F-03 | verificada | 3 BAJO |  |
