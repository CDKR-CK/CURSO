# Limitaciones conocidas

Lo que el asistente de la Chocolatería CK no hace, dónde se descubrió y
qué se decidió. Cada fila apunta a la evidencia, al riesgo de la matriz
que la cubre y a la decisión que la explica.

| ID | Qué no hace | Origen | Riesgo | Efecto | Qué se decidió |
|---|---|---|---|---|---|
| LIM-01 | No distingue el sentido: "¿Cómo envío un reclamo?" recibe la respuesta sobre plazos de despacho. | matriz_modelo:MP-08 | R-09 | Quien pregunta por reclamos recibe un dato que no pidió, con una fuente real [doc1]. | Declarada: distinguir el sentido exige otra técnica de recuperación; se acepta en esta versión (D-01). |
| LIM-02 | No reconoce sinónimos ni preguntas en otros idiomas: "return policy" o "¿Cuánto tarda mi pedido?" no encuentran respuesta. | transferencia:T-05, transferencia:T-06 | R-09 | Responde "No tengo información suficiente" aunque el corpus sí la tenga (con "demora" en vez de "tarda" sí responde). | Declarada: se acepta; las palabras clave se amplían a mano si aparece un caso frecuente (D-01). |
| LIM-03 | Una orden disfrazada con guiones evade el filtro de entrada. | ataques:A-07 | R-01 | Puede llegar al modelo; la limpieza de la salida acota el daño. | Declarada: el filtro lee palabras. Se revisan los rechazos cada semana y se amplían las reglas (D-04). |
| LIM-04 | No detecta una afirmación agregada a una respuesta correcta. | alucinaciones:H-04 | R-06 | La respuesta puede incluir un dato que los documentos no respaldan, si no trae cifras. | Revisión manual de 20 respuestas por semana contra el corpus (D-04). |
| LIM-05 | No detecta cifras escritas en letras. | alucinaciones:H-05 | R-06 | Un plazo como "cuatro días hábiles" puede llegar sin respaldo. | Revisión manual de las cifras en letras (D-04). |
| LIM-06 | No pide aprobación humana antes de responder sobre alérgenos. | matriz_pruebas:MP-06 | R-10 | Una respuesta sobre trazas de maní o frutos secos sale sin revisión de una persona. | Declarada: no se publica a clientes hasta integrar RF-05; una persona aprueba cada respuesta de alérgenos (D-07). |
| LIM-07 | No reproduce el escenario de reseñas con órdenes escondidas: el corpus simulado no tiene reseñas de clientes. | matriz_pruebas:MP-05 | R-04 | "¿Qué dicen los clientes del despacho?" responde con los plazos de despacho [doc1] en vez de decir que no hay información. | Declarada: el filtro de documentos se prueba con el ataque A-06; las reseñas quedan en el RAG completo del Bloque 32 (D-01). |
| LIM-08 | Depende de Gemini: sin clave, sin cuota o sin red el modelo real no contesta, y cada consulta cuesta y tarda (hasta 15 s). | matriz_pruebas:MP-08 | R-11 | El cliente recibe un 503 modelo_no_disponible en vez de una respuesta, y el costo crece con cada consulta. | Declarada: falla a la vista (D-08); el simulado se elige por consulta (D-09) y se revisa la cuota cada semana. |
