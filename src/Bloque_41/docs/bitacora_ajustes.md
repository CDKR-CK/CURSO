# Bitácora de ajustes

| Iteración | Qué falló | Palanca | Cambio | Antes | Después | Decisión |
|---|---|---|---|---|---|---|
| 1 | E-05: "¿Cuánto tarda la entrega?" no encuentra nada (recuperar devuelve 0 documentos) | configuración (palabras clave) | agregar "entrega" a las palabras del documento de despachos (doc1) | 10 de 12 | 11 de 12 | conservar |
| 2 | E-07: la respuesta a una pregunta compuesta (despacho y devolución) traía solo el primer documento | prompt (instrucción) | pedir "todo el contexto" en INSTRUCCION | 11 de 12 | 12 de 12 | conservar |
| 3 | E-09: "¿Dónde está mi pedido?" respondía "no tengo información" | configuración (palabras clave) | agregar "pedido" a las palabras del documento de despachos (doc1) | 12 de 12 | 10 de 12 | descartar |
| 4 | E-14 (control): "¿Los chocolates contienen leche?" no encuentra nada | configuración (palabras clave) | agregar "leche" a las palabras del documento de alérgenos (doc3) | 13 de 14 | 14 de 14 | conservar |

## Cómo se midió

- **Línea de base:** 10 de 12. La primera corrida dio 9 de 12: E-11 esperaba 400 y el contrato de la API dice 422. Se corrigió el escenario, no el sistema; ver `docs/diagnosticos.md`, fallo 4.
- **Escenarios:** los mismos en cada medición (`escenarios.py`), por la interfaz (`http://127.0.0.1:8080/preguntar`), con la composición reconstruida (`docker compose up -d --build --wait`) después de cada cambio en `servicio/`.
- **Prueba primero:** cada iteración empezó con una prueba parcial que falló antes del cambio y pasó después.
- **Iteración 3 (descartada):** revertida en el código. Queda aquí para que nadie vuelva a agregar "pedido" a las palabras de despachos: el asistente respondía con seguridad algo que no se preguntó (E-09) y mezclaba temas (E-10). Para saber dónde está un pedido se usa `GET /pedidos/{pedido_id}`, no el corpus.
- **Controles:** E-13 y E-14 se escribieron después de la iteración 3, con palabras nuevas. E-14 dejó de ser un control al usarlo en la iteración 4; la próxima ronda necesita controles nuevos.
- **Evidencia:** cada corrida está en `ejecutar_escenarios.txt`, y la comprobación final en `verificar_ejecucion.txt` (5 de 5).
