# Registro de pruebas de la API - CHOCOLATERIA CK

Fecha: 30/11/2026 - 21:14:12

Servicio probado: http://127.0.0.1:8000 (cliente: httpx2)

Resultado: 15 de 15 casos cumplidos

| Caso | Descripción | Petición | Esperado | Obtenido | Resultado |
|---|---|---|---|---|---|
| V-01 | CA-01/CA-02: consulta con respaldo cita [doc1] | `POST /consulta {"pregunta": "¿Cuánto demora un despacho...` | 200 | 200 | PASA |
| V-02 | CA-12: consulta sin respaldo, fuentes vacia | `POST /consulta {"pregunta": "¿Tienen tienda física en V...` | 200 | 200 | PASA |
| V-03 | RF-03: estado de un pedido existente | `GET /pedidos/CH-1001` | 200 | 200 | PASA |
| V-04 | comprobacion de salud | `GET /salud` | 200 | 200 | PASA |
| V-05 | pregunta con espacios sobrantes se recorta | `POST /consulta {"pregunta": "   ¿Puedo devolver un prod...` | 200 | 200 | PASA |
| I-01 | falta el campo pregunta | `POST /consulta {}` | 422 | 422 | PASA |
| I-02 | CA-03: pregunta vacia | `POST /consulta {"pregunta": ""}` | 422 | 422 | PASA |
| I-03 | pregunta solo con espacios | `POST /consulta {"pregunta": "   "}` | 422 | 422 | PASA |
| I-04 | pregunta de 600 caracteres | `POST /consulta {"pregunta": "aaaaaaaaaaaaaaaaaaaaaaaaaa...` | 422 | 422 | PASA |
| I-05 | pregunta con tipo incorrecto | `POST /consulta {"pregunta": 123}` | 422 | 422 | PASA |
| I-06 | cuerpo que no es JSON valido | `POST /consulta {"pregunta": ` | 422 | 422 | PASA |
| I-07 | numero de pedido mal formado | `GET /pedidos/ABC` | 422 | 422 | PASA |
| I-08 | pedido que no existe | `GET /pedidos/CH-9999` | 404 | 404 | PASA |
| I-09 | metodo no permitido (GET a ruta solo POST) | `GET /consulta` | 405 | 405 | PASA |
| I-10 | ruta que no existe | `GET /ruta-inexistente` | 404 | 404 | PASA |
