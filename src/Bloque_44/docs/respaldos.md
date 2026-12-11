# Componentes de respaldo (CHOCOLATERÍA CK)

## Inventario de piezas

| Pieza | Estado | Respaldo |
|---|---|---|
| Interfaz y API | real | no necesita |
| Recuperación (corpus doc1 a doc10 en `cadena.py`) | simulada a propósito | no necesita |
| Datos de pedidos (`PEDIDOS` en `logica.py`) | simulados a propósito | no necesita |
| Modelo (Gemini) | incompleta: el cliente no está integrado (`CLIENTE_INTEGRADO = False`) | `ModeloRespaldo` |

## Respaldo vigente

| Pieza incompleta | Respaldo | Mismo contrato | Cómo se activa | Cómo se ve | Condición de retiro |
|---|---|---|---|---|---|
| Modelo real (Gemini) | `ModeloRespaldo` en `servicio/respaldo.py` | `generar(prompt)` devuelve un texto; sin contexto responde `SIN_INFORMACION` | `MODELO=real` y `PERMITIR_RESPALDO=1` | `/salud` muestra `modelo_activo: respaldo` | `CLIENTE_INTEGRADO = True` y los tres tests de contrato del modelo real pasan sin omitirse |

## Reglas de este proyecto

- El respaldo nunca se activa solo: sin `PERMITIR_RESPALDO=1`, un modelo real no disponible produce un error 503 `modelo_no_disponible` a la vista, y Docker marca la API como `unhealthy`.
- Toda ejecución que use el respaldo lo declara en su registro (`docs/registro_ejecucion.md`, fila "Modelo" y sección "Qué no se probó").
- El respaldo se retira cuando se cumple la condición de la tabla.

## Cuál es el motivo en esta solución

El `.env` de la raíz del repositorio tiene `GEMINI_API_KEY`, así que en Docker el motivo no es la clave sino el cliente:

| Dónde | `/salud` con `MODELO=real` y sin permiso |
|---|---|
| Docker (con el `.env`) | 503, `"motivo": "el cliente de Gemini aun no esta integrado"` |
| Pruebas (`test_respaldo.py` borra la clave con `monkeypatch`) | 503, `"motivo": "falta GEMINI_API_KEY"` |

En ningún caso se llama a Gemini ni se muestra el valor de la clave.

## Evidencia (salida completa en `ejecutar_escenarios.txt`)

| Qué se mira | Sin `PERMITIR_RESPALDO` | Con `PERMITIR_RESPALDO=1` |
|---|---|---|
| Arranque de la API | `unhealthy`; `--wait` termina con error. | `healthy`; `--wait` termina bien. |
| `/salud` | 503, `"estado": "error"`, `"modelo_activo": "ninguno"`. | `"estado": "ok"`, `"modelo_activo": "respaldo"`. |
| Una consulta | 503 `modelo_no_disponible` (API y interfaz). | Una respuesta normal con fuentes `[docN]`. |
| Escenarios | 2 de 14 (solo E-11 y E-12, entrada inválida, 422). | 14 de 14 por la interfaz y por la API. |

## Comandos (PowerShell, desde la carpeta del bloque)

Sin respaldo (debe fallar a la vista):

```powershell
$env:MODELO = "real"; docker compose up -d --wait --wait-timeout 90
```

Con respaldo permitido:

```powershell
$env:MODELO = "real"; $env:PERMITIR_RESPALDO = "1"; docker compose up -d --wait --wait-timeout 90
```

Volver al modo normal (borrar las variables de la terminal y recrear la API):

```powershell
Remove-Item Env:MODELO, Env:PERMITIR_RESPALDO -ErrorAction SilentlyContinue; docker compose up -d --wait
```
