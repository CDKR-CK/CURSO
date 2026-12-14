# Registro de ejecución

<!-- AUTO:INICIO -->
## Ejecución

| Campo | Valor |
|---|---|
| Fecha (UTC) | 2026-12-14 22:27:40 |
| Commit del código | c87ecc5 (con cambios sin confirmar) |
| Python | 3.14.10 |
| Imágenes | chocolateria/api:1.0 (healthy), chocolateria/interfaz:1.0 (healthy) |

## Componentes

| Componente | Modo | Detalle |
|---|---|---|
| Interfaz web | real | contenedor chocolateria/interfaz |
| API | real | contenedor chocolateria/api |
| Recuperación | simulado | corpus doc1 a doc10 en memoria (cadena.py) |
| Datos de pedidos | simulado | PEDIDOS en logica.py |
| Modelo de los escenarios | simulado | cada consulta pide modelo=simulado (ejecutar_escenarios.py) |
| Modelo | real | Gemini (GEMINI_MODELO), el modelo por omision de la API |

## Resultados

- Escenarios: 14 de 14 cumplidos (por la interfaz).
- Pruebas automáticas: 165 pasan, 0 fallan.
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

Gate 3, con la composición reconstruida (`docker compose up -d --build --wait`) y la clave en el `.env` de la raíz: la API quedó healthy con `"modelo_activo": "real"` (gemini-3.5-flash-lite) y la interfaz también. Los 14 escenarios pasaron por la interfaz (puerto 8080) pidiendo el modelo simulado, y una segunda corrida dio los mismos resultados. Aparte, una consulta por la interfaz con el modelo real ("¿Cuál es el plazo para devolver?") respondió con Gemini, con sus propias palabras, "5 días corridos" y la fuente [doc2]; el saludo "Hola" respondió con los temas que atiende sin llamar al modelo.

## Qué no se probó

Los 14 escenarios con Gemini: piden el modelo simulado, porque sus textos esperados son literales del corpus y cada corrida con el modelo real costaría cuota. Gemini se probó con una consulta manual y con las pruebas que se omiten sin GEMINI_API_KEY. Tampoco se probó una cuota agotada real ni una red caída (están cubiertas con un cliente falso en tests/parciales/test_respaldo.py), ni más de un cliente a la vez, ni un corpus mayor que doc1 a doc10.

## Siguiente paso

Confirmar el código del Gate 3 en git y volver a generar este registro con la composición levantada (`python registrar_ejecucion.py`), para que el commit quede "sin cambios" y `python verificar_registro.py` cumpla 6 de 6.
