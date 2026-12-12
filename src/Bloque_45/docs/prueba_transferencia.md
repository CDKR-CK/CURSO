# Prueba de transferencia

Fecha: 2026-12-11
Lector: Marta, companera de curso, en Windows 11
Meta: llegar a la primera respuesta en 30 minutos o menos y sin preguntas.
Huella del registro: af60771afc79

## Pasadas

| Pasada | Minutos | Preguntas al autor | Resultado |
|--------|---------|--------------------|-----------|
| 1 | 34 | 2 | no cumple |
| 2 | 19 | 0 | cumple |

## Observaciones

| ID | Pasada | Momento | Que paso | Causa | Arreglo | Estado |
|----|--------|---------|----------|-------|---------|--------|
| T-01 | 1 | usar la API | Probo /pedidos/CH-1003 y recibio 404. La referencia nombra CH-1001 y CH-1002, pero no dice que sean los unicos. | documentacion | Tabla de pedidos que existen en docs/api.md y la misma frase en Como comprobar del README. | resuelta |
| T-02 | 1 | usar la API | No entendio la diferencia entre modelo y modelo_activo en /salud. | documentacion | Tabla con el significado de los campos de /salud. | resuelta |
| T-03 | 1 | usar la API | En Windows PowerShell 5.1, curl no acepto el cuerpo JSON de /consulta. | entorno | Un ejemplo en Python, de una linea, junto a cada curl. | resuelta |
| T-04 | 1 | probar un error | Arranco con MODELO=real, recibio 503 en /salud y la tabla de respuestas de /salud solo listaba el 200. | documentacion | El 503 se declara en /salud y /consulta, con los ejemplos E-08 y E-09. | resuelta |
| T-05 | 1 | hacer preguntas | Pregunto "return policy" y el servicio no encontro respuesta. | producto | Se declara como limitacion: solo reconoce palabras clave en espanol. | declarada |
| T-06 | 1 | hacer preguntas | Pregunto "Cuanto tarda mi pedido?" y no hubo respuesta: "tarda" no es una palabra clave (si lo es "demora"). | producto | Es la misma limitacion: no entiende sinonimos. | declarada |
