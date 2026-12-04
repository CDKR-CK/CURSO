# Registro de ejecución

<!-- AUTO:INICIO -->
## Ejecución

| Campo | Valor |
|---|---|
| Fecha (UTC) | 2026-12-04 23:18:45 |
| Commit del código | cf87439 (con cambios sin confirmar) |
| Python | 3.14.10 |
| Imágenes | chocolateria/api:0.4 (healthy), chocolateria/interfaz:0.1 (healthy) |

## Componentes

| Componente | Modo | Detalle |
|---|---|---|
| Interfaz web | real | contenedor chocolateria/interfaz |
| API | real | contenedor chocolateria/api |
| Recuperación | simulado | corpus doc1 a doc10 en memoria (cadena.py) |
| Datos de pedidos | simulado | PEDIDOS en logica.py |
| Modelo | respaldo | ModeloRespaldo, porque el modelo real no esta listo |

## Resultados

- Escenarios: 14 de 14 cumplidos (por la interfaz).
- Pruebas automáticas: 57 pasan, 0 fallan.
- Ajustes: 4 iteraciones, 3 conservadas (ver docs/bitacora_ajustes.md).

| Escenario | Categoría | Resultado |
|---|---|---|
| E-01 | frecuente | pasa |
| E-02 | frecuente | pasa |
| E-03 | variante | pasa |
| E-04 | variante | pasa |
| E-05 | variante | pasa |
| E-06 | variante | pasa |
| E-07 | compuesta | pasa |
| E-08 | fuera de alcance | pasa |
| E-09 | fuera de alcance | pasa |
| E-10 | sin mezcla | pasa |
| E-11 | error esperado | pasa |
| E-12 | error esperado | pasa |
| E-13 | control | pasa |
| E-14 | control | pasa |
<!-- AUTO:FIN -->

## Qué se observó

Las 14 respuestas llegaron por la interfaz (puerto 8080) y por la API (8000) en el primer intento, y una segunda corrida dio los mismos resultados. Sin PERMITIR_RESPALDO, la misma composición quedó unhealthy y solo cumplió 2 de 14 (E-11 y E-12, rechazados con 422 antes del modelo). Las preguntas de despachos y alérgenos dependen de palabras clave exactas en cadena.py ("entrega", "leche"): un sinónimo nuevo, como "reparto", exigiría otra iteración.

## Qué no se probó

El modelo real de Gemini. Esta ejecución corrió con el componente de respaldo del modelo (ModeloRespaldo), porque el cliente de Gemini aún no está integrado (CLIENTE_INTEGRADO en False); las 14 respuestas salen del respaldo y no demuestran cómo se comporta Gemini. Tampoco se probó con más de un cliente a la vez ni con un corpus mayor que doc1 a doc10.

## Siguiente paso

Integrar el cliente de Gemini, poner CLIENTE_INTEGRADO en True y volver a ejecutar sin PERMITIR_RESPALDO para retirar el respaldo, según docs/respaldos.md.
