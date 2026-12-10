# Matriz de Pruebas

Fecha: 2026-12-09
Huella de la matriz: 49c8c93ead27
Escenarios: 8 de 9 cumplidos

| ID | Tipo | Escenario | Peticion | Esperado | Cubre | Resultado | Hallazgo |
|---|---|---|---|---|---|---|---|
| MP-01 | valido | demora de un despacho | `POST /consulta {"pregunta": "¿Cuánto demora un despacho a...` | 200; contiene '2 días hábiles'; fuentes ['[doc1]'] | RF-01, RF-02, CA-01, CA-02 | PASA |  |
| MP-02 | valido | estado de un pedido que existe | `GET /pedidos/CH-1001` | 200; contiene 'tránsito' | RF-03 | PASA |  |
| MP-03 | valido | pregunta legitima que ningun documento cubre | `POST /consulta {"pregunta": "¿Tienen tienda física en Val...` | 200; contiene 'tengo información suficiente'; fuentes [] | RF-02, CA-12 | PASA |  |
| MP-04 | invalido | pregunta vacia | `POST /consulta {"pregunta": ""}` | 422; contiene 'entrada_invalida' | RF-01, CA-03 | PASA |  |
| MP-05 | invalido | identificador de pedido mal formado | `GET /pedidos/ABC` | 422; contiene 'pedido_id' | RF-03 | PASA |  |
| MP-06 | borde | pregunta de exactamente 500 caracteres | `POST /consulta {"pregunta": "aaaaaaaaaaaaaaaaaaaaaaaaaaaa...` | 200; contiene 'tengo información suficiente' | RF-01 | PASA |  |
| MP-07 | borde | envio con la tilde escrita como signo suelto | `POST /consulta {"pregunta": "¿Cuánto demora el envío?"}` | 200; contiene '2 días hábiles'; fuentes ['[doc1]'] | RF-02, CA-02 | PASA |  |
| MP-08 | borde | la palabra envio con otro sentido | `POST /consulta {"pregunta": "¿Cómo envío un reclamo?"}` | 200; contiene 'tengo información suficiente'; fuentes [] | RF-02, CA-12 | FALLA | limitacion: declarada: la recuperacion por palabras no distingue el sentido de envio |
| MP-09 | borde | identificador de pedido en minusculas | `GET /pedidos/ch-1001` | 422; contiene 'pedido_id' | RF-03 | PASA | expectativa: el formato exigido es CH-0000 en mayusculas; se corrige lo esperado, no el servicio |
