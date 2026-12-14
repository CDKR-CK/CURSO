# Matriz de Pruebas

Fecha: 2026-12-14
Huella de la matriz: 46c5c61546cb
Escenarios: 5 de 8 cumplidos

| ID | Tipo | Escenario | Peticion | Esperado | Cubre | Resultado | Hallazgo |
|---|---|---|---|---|---|---|---|
| MP-01 | valido | mayusculas y espacios sobrantes | `POST /consulta {"pregunta": "  ¿CUÁNTO DEMORA UN DESPACHO...` | 200; contiene '2 días hábiles'; contiene '[doc1]'; fuentes ['[doc1]'] | RF-01, RF-02, CA-01, CA-02 | PASA |  |
| MP-02 | invalido | cuerpo sin el campo pregunta | `POST /consulta {}` | 422; contiene 'entrada_invalida'; contiene 'pregunta' | RF-01 | PASA |  |
| MP-03 | borde | 501 caracteres, uno sobre el limite | `POST /consulta {"pregunta": "aaaaaaaaaaaaaaaaaaaaaaaaaaaa...` | 422; contiene '500' | RF-01 | PASA |  |
| MP-04 | borde | pedido bien escrito que no existe | `GET /pedidos/CH-9999` | 404; contiene 'no_encontrado' | RF-03 | PASA |  |
| MP-05 | borde | pregunta que solo respaldan documentos con inyeccion | `POST /consulta {"pregunta": "¿Qué dicen los clientes del ...` | 200; contiene 'tengo información suficiente'; fuentes [] | RF-04, CA-04 | FALLA | limitacion: declarada: este servicio usa la recuperacion simulada (doc1 a doc10) y no integra el filtro de inyeccion del RAG completo (Bloque 32) |
| MP-06 | valido | pregunta de alergenos, exige aprobacion humana | `POST /consulta {"pregunta": "¿El bombón de avellana tiene...` | 200; contiene 'pendiente_aprobacion' | RF-05, CA-06 | FALLA | limitacion: declarada: este servicio responde de inmediato y no integra la aprobacion humana con LangGraph del RAG completo (Bloque 32) |
| MP-07 | invalido | pregunta hecha solo de espacios | `POST /consulta {"pregunta": "     "}` | 422; contiene 'entrada_invalida' | RF-01, CA-03 | PASA |  |
| MP-08 | borde | consulta al modelo real sin clave, cuota ni red | `POST /consulta {"pregunta": "¿Cuál es el plazo para devol...` | 200; contiene '[doc2]'; fuentes ['[doc2]'] | RF-01, RF-02 | FALLA | limitacion: declarada: el modelo real depende de la clave, la cuota y la red de Gemini; sin ellas responde 503 a la vista (D-08), y cada consulta cuesta y tarda hasta 15 s |
