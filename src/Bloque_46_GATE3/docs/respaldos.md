# Componentes de respaldo (CHOCOLATERÍA CK)

## Estado actual: respaldo retirado (Gate 3)

El único respaldo del proyecto (`ModeloRespaldo`, que reemplazaba al modelo
real mientras el cliente de Gemini estaba incompleto) **se retiró** en el
Gate 3 porque se cumplió su condición de retiro. Hoy no hay ninguna pieza
incompleta con respaldo.

## Inventario de piezas

| Pieza | Estado | Respaldo |
|---|---|---|
| Interfaz y API | real | no necesita |
| Recuperación (corpus doc1 a doc10 en `cadena.py`) | simulada a propósito (D-01) | no necesita |
| Datos de pedidos (`PEDIDOS` en `logica.py`) | simulados a propósito | no necesita |
| Modelo (Gemini, `gemini-3.5-flash-lite`) | **real**: cliente integrado con google-genai (`CLIENTE_INTEGRADO = True`) | retirado |
| Modelo simulado (`ModeloSimulado`) | real, para pruebas y demostraciones; se elige con `MODELO=simulado` o con el campo `"modelo": "simulado"` (D-09) | no es un respaldo: nunca reemplaza al real sin que se pida |

## Condición de retiro y cómo se cumplió

| Condición (Bloque 41) | Cómo se cumplió | Evidencia |
|---|---|---|
| `CLIENTE_INTEGRADO = True` | `ModeloReal.generar()` llama a Gemini con google-genai, con una espera máxima de 15 s; todo error (clave, cuota, red, tiempo) es `ModeloNoDisponible` → 503. | `servicio/respaldo.py` |
| Los tres tests de contrato del modelo real pasan sin omitirse | `test_contrato_devuelve_un_texto[real]`, `test_contrato_sin_contexto_dice_que_no_sabe[real]` y `test_contrato_tiene_un_nombre_que_se_puede_mostrar[real]` pasan cuando hay `GEMINI_API_KEY` en el entorno. Sin clave se omiten, para que las pruebas automáticas no usen la red ni tengan costo. | `tests/parciales/test_respaldo.py` |
| (agregado) Los errores de Gemini se convierten en 503 sin mostrar la clave | Se prueban con un módulo falso que reemplaza a google-genai: cuota (429), clave (400), caída (503) y red (TimeoutError). | `tests/parciales/test_respaldo.py` |

## Qué se retiró

- La clase `ModeloRespaldo` y la variable `PERMITIR_RESPALDO` (código,
  `compose.yaml`, `.env.example`, README y pruebas).
- La regla de la decisión D-02 que activaba el respaldo; D-02 queda
  **reemplazada** por D-08.

## Reglas que se mantienen

- El servicio **falla a la vista**: si el modelo real no puede responder,
  la API devuelve 503 `modelo_no_disponible` con el motivo, `/salud` responde
  503 con `"modelo_activo": "ninguno"` y Docker marca la API como `unhealthy`.
- Nunca se contesta con otro modelo sin avisar: la respuesta de
  `/consulta` trae el campo `modelo` con el que contestó (D-09).
- La limitación que queda (dependencia de la clave, la cuota, la red y el
  costo de Gemini) se declara como LIM-08 y se vigila como riesgo R-11.

## Comandos (PowerShell, desde la carpeta del bloque)

Con Gemini (por omisión; necesita `GEMINI_API_KEY` en el `.env` de la raíz):

```powershell
docker compose up -d --build --wait
```

Con el modelo simulado para toda la API (sin red ni costo):

```powershell
$env:MODELO = "simulado"; docker compose up -d --wait
```

Volver al modo normal (borrar la variable de la terminal y recrear la API):

```powershell
Remove-Item Env:MODELO -ErrorAction SilentlyContinue; docker compose up -d --wait
```
