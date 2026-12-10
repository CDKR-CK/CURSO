# Comandos de pytest (Bloques 39 a 43)

Todos se ejecutan desde la raíz del bloque (`Bloque_43`), con el entorno virtual activo, usando `python -m pytest`.

Las cifras son las de este proyecto (Bloque 43, 09/12/2026). Entre paréntesis, las del curso cuando son distintas: el curso cuenta los 14 casos HTTP de `tests/test_api.py`, que aquí está vacío, y no suma las pruebas de configuración, envíos y contratos.

Desde el Bloque 41 hay **3 pruebas omitidas (skipped)** a propósito: las de contrato del modelo real, que no está integrado (`tests/parciales/test_respaldo.py`). Se omiten con el motivo escrito y dejan de omitirse cuando el cliente de Gemini esté listo.

- `-q` (quiet): un punto por prueba y un resumen.
- `-qq`: imprime aún menos.

---

## 1. Ejecutar pruebas

| Qué quieres hacer | Comando | Qué obtienes |
|---|---|---|
| Toda la suite | `python -m pytest -q` | Parciales, de cadena, contratos, respaldo, ejecutor de la matriz, fundamentación, seguridad y casos HTTP. **87 passed, 3 skipped** |
| Toda la suite, con el motivo de cada omisión | `python -m pytest -q -rs` | Igual, más una línea `SKIPPED ... modelo real no disponible: falta GEMINI_API_KEY` por cada omitida (Bloque 41). |
| Solo las parciales y de cadena | `python -m pytest tests/parciales -q` | Todo lo de la carpeta. **87 passed, 3 skipped** |
| Las pruebas del respaldo, con detalle | `python -m pytest tests/parciales/test_respaldo.py -v -rs` | Elección del modelo, contrato para simulado, respaldo y real, y salud/503. **16 passed, 3 skipped** |
| Un solo archivo | `python -m pytest tests/parciales/test_recuperar.py -q` | Las pruebas de un componente. **9 passed** (curso: 8) |
| Una sola prueba | `python -m pytest tests/parciales/test_recuperar.py::test_no_distingue_mayusculas_ni_tildes -q` | Esa prueba y ninguna otra. **1 passed** |
| Las pruebas del ejecutor de la matriz (Bloque 42) | `python -m pytest tests/parciales/test_matriz.py -q` | Comparación de lo esperado con la respuesta y huella de la matriz. **6 passed** |
| Las reglas de fundamentación (Bloque 43) | `python -m pytest tests/parciales/test_fundamentacion.py -q` | Cifras, documentos y respuestas sin respaldo; una de límite (cifra en letras). **9 passed** (curso: 8) |
| Las defensas de entrada y salida (Bloque 43) | `python -m pytest tests/parciales/test_seguridad.py -q` | Ataques, preguntas legítimas y limpieza de salida; una de límite (guiones). **14 passed** |
| Filtrar por palabra del nombre | `python -m pytest -k contrato -q` | Solo las pruebas con "contrato" en el nombre. **20 passed, 3 skipped, 67 deselected** |

## 2. Cuando algo falla

| Qué quieres hacer | Comando | Qué obtienes |
|---|---|---|
| Detenerse en el primer fallo | `python -m pytest -x -q` | Para en el primer FAILED. Útil al introducir un defecto. |
| Repetir solo lo que falló | `python -m pytest --lf -q` | Vuelve a ejecutar solo las pruebas que fallaron la vez anterior. |
| Menos texto en los fallos | `python -m pytest --tb=short -q` | Resumen corto del error en lugar del traceback completo. |
| Sin traceback | `python -m pytest tests/parciales -q --tb=no` | Solo la lista de FAILED (usado en el diagnóstico del Bloque 39-02). |

## 3. Ver y listar

| Qué quieres hacer | Comando | Qué obtienes |
|---|---|---|
| Ver cada prueba por su nombre | `python -m pytest tests/parciales -v` | Una línea por prueba con PASSED o FAILED. |
| Listar sin ejecutar | `python -m pytest --collect-only -q tests/parciales` | Los nombres de las pruebas que pytest encuentra, sin correrlas. **67 tests collected**. Sirve ante "no tests ran". |
