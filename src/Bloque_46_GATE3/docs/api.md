# Referencia de la API

Generado por `generar_api_md.py`: cada respuesta es la que el servicio devuelve. No se edita a mano.

Direccion base: http://127.0.0.1:8000

## GET /salud

Comprobar el servicio.

Dice que modelo atiende (modelo_activo). Sin modelo disponible responde 503,
y el control de salud de Docker marca el contenedor como no sano.

**Respuestas**

| Estado | Significado |
|--------|-------------|
| 200 | Respuesta correcta. |
| 503 | El modelo pedido no está disponible. |

**Campos de la respuesta**

| Campo | Significado |
|-------|-------------|
| `estado` | ok si hay un modelo que pueda responder; error si no. |
| `modelo_activo` | Modelo que atiende por omision (variable MODELO): real (Gemini) o simulado. Con estado error, ninguno. |
| `entorno` | Valor de ENTORNO: desarrollo o produccion. |
| `modelo` | configurado si hay GEMINI_API_KEY; sin clave si no. |
| `gemini_modelo` | Valor de GEMINI_MODELO: el modelo de Gemini que usa el modelo real (por omision gemini-3.5-flash-lite). |
| `motivo` | Solo con estado error: por que no hay modelo. |

**Ejemplos**

#### E-01. El servicio esta listo

```
curl -s http://127.0.0.1:8000/salud
```

En Windows PowerShell, o si prefieres Python:

```
python -c "import httpx2; r = httpx2.get('http://127.0.0.1:8000/salud'); print(r.status_code, r.json())"
```

Respuesta: estado **200**.

```json
{
  "estado": "ok",
  "modelo_activo": "simulado",
  "entorno": "desarrollo",
  "modelo": "sin clave",
  "gemini_modelo": "gemini-3.5-flash-lite"
}
```

#### E-08. El servicio pide un modelo que no esta disponible

Se obtiene arrancando el servicio con `MODELO=real` y sin `GEMINI_API_KEY`.

```
curl -s http://127.0.0.1:8000/salud
```

En Windows PowerShell, o si prefieres Python:

```
python -c "import httpx2; r = httpx2.get('http://127.0.0.1:8000/salud'); print(r.status_code, r.json())"
```

Respuesta: estado **503**.

```json
{
  "entorno": "desarrollo",
  "modelo": "sin clave",
  "gemini_modelo": "gemini-3.5-flash-lite",
  "estado": "error",
  "modelo_activo": "ninguno",
  "motivo": "falta GEMINI_API_KEY"
}
```

## POST /consulta

Consultar la información de la tienda.

Devuelve la respuesta y los documentos [docN] que la respaldan.

Si la información de la tienda no cubre la pregunta, la respuesta lo dice
y la lista de fuentes va vacía (resultado válido, 200). El campo opcional
"modelo" elige real (Gemini) o simulado; la respuesta dice cuál contestó.

**Cuerpo (JSON)**

| Campo | Regla | Descripcion |
|-------|-------|-------------|
| `pregunta` | 3 a 500 caracteres | Pregunta del cliente, en lenguaje natural, entre 3 y 500 caracteres. |
| `modelo` | sin restriccion | Modelo que debe contestar: real (Gemini) o simulado. Opcional: si no viene, se usa el de la variable MODELO. |

**Respuestas**

| Estado | Significado |
|--------|-------------|
| 200 | Respuesta correcta. |
| 422 | Entrada inválida. |
| 503 | El modelo pedido no está disponible. |

**Ejemplos**

#### E-02. Una pregunta que los documentos responden

```
curl -s -X POST http://127.0.0.1:8000/consulta \
  -H "Content-Type: application/json" \
  -d '{"pregunta": "¿Cuál es el plazo para devolver?", "modelo": "simulado"}'
```

En Windows PowerShell, o si prefieres Python:

```
python -c "import httpx2; r = httpx2.post('http://127.0.0.1:8000/consulta', json={'pregunta': '¿Cuál es el plazo para devolver?', 'modelo': 'simulado'}); print(r.status_code, r.json())"
```

Respuesta: estado **200**.

```json
{
  "respuesta": "Devoluciones: se aceptan dentro de 5 días corridos desde la recepción, con el producto sellado y su boleta. [doc2]",
  "fuentes": [
    "[doc2]"
  ],
  "modelo": "simulado"
}
```

#### E-03. Una pregunta que los documentos no cubren

```
curl -s -X POST http://127.0.0.1:8000/consulta \
  -H "Content-Type: application/json" \
  -d '{"pregunta": "¿Venden gift cards?"}'
```

En Windows PowerShell, o si prefieres Python:

```
python -c "import httpx2; r = httpx2.post('http://127.0.0.1:8000/consulta', json={'pregunta': '¿Venden gift cards?'}); print(r.status_code, r.json())"
```

Respuesta: estado **200**.

```json
{
  "respuesta": "No tengo información suficiente para responder esa pregunta.",
  "fuentes": [],
  "modelo": "simulado"
}
```

#### E-04. Falta el campo pregunta

```
curl -s -X POST http://127.0.0.1:8000/consulta \
  -H "Content-Type: application/json" \
  -d '{"question": "plazo para devolver"}'
```

En Windows PowerShell, o si prefieres Python:

```
python -c "import httpx2; r = httpx2.post('http://127.0.0.1:8000/consulta', json={'question': 'plazo para devolver'}); print(r.status_code, r.json())"
```

Respuesta: estado **422**.

```json
{
  "codigo": "entrada_invalida",
  "mensaje": "La peticion no cumple el formato esperado.",
  "campos": [
    {
      "campo": "pregunta",
      "problema": "Field required"
    }
  ]
}
```

#### E-09. Una consulta cuando el modelo no esta disponible

Se obtiene arrancando el servicio con `MODELO=real` y sin `GEMINI_API_KEY`.

```
curl -s -X POST http://127.0.0.1:8000/consulta \
  -H "Content-Type: application/json" \
  -d '{"pregunta": "¿Cuál es el plazo para devolver?"}'
```

En Windows PowerShell, o si prefieres Python:

```
python -c "import httpx2; r = httpx2.post('http://127.0.0.1:8000/consulta', json={'pregunta': '¿Cuál es el plazo para devolver?'}); print(r.status_code, r.json())"
```

Respuesta: estado **503**.

```json
{
  "codigo": "modelo_no_disponible",
  "mensaje": "El modelo no esta disponible: falta GEMINI_API_KEY."
}
```

#### E-10. Se pide el modelo real y no hay clave

```
curl -s -X POST http://127.0.0.1:8000/consulta \
  -H "Content-Type: application/json" \
  -d '{"pregunta": "¿Cuál es el plazo para devolver?", "modelo": "real"}'
```

En Windows PowerShell, o si prefieres Python:

```
python -c "import httpx2; r = httpx2.post('http://127.0.0.1:8000/consulta', json={'pregunta': '¿Cuál es el plazo para devolver?', 'modelo': 'real'}); print(r.status_code, r.json())"
```

Respuesta: estado **503**.

```json
{
  "codigo": "modelo_no_disponible",
  "mensaje": "El modelo no esta disponible: falta GEMINI_API_KEY."
}
```

#### E-11. Un modelo que no existe

```
curl -s -X POST http://127.0.0.1:8000/consulta \
  -H "Content-Type: application/json" \
  -d '{"pregunta": "¿Cuál es el plazo para devolver?", "modelo": "gpt"}'
```

En Windows PowerShell, o si prefieres Python:

```
python -c "import httpx2; r = httpx2.post('http://127.0.0.1:8000/consulta', json={'pregunta': '¿Cuál es el plazo para devolver?', 'modelo': 'gpt'}); print(r.status_code, r.json())"
```

Respuesta: estado **422**.

```json
{
  "codigo": "entrada_invalida",
  "mensaje": "La peticion no cumple el formato esperado.",
  "campos": [
    {
      "campo": "modelo",
      "problema": "Input should be 'real' or 'simulado'"
    }
  ]
}
```

#### E-12. Un saludo

```
curl -s -X POST http://127.0.0.1:8000/consulta \
  -H "Content-Type: application/json" \
  -d '{"pregunta": "Hola"}'
```

En Windows PowerShell, o si prefieres Python:

```
python -c "import httpx2; r = httpx2.post('http://127.0.0.1:8000/consulta', json={'pregunta': 'Hola'}); print(r.status_code, r.json())"
```

Respuesta: estado **200**.

```json
{
  "respuesta": "¡Hola! Soy el asistente de la Chocolatería CK. Puedo ayudarte con despachos, devoluciones, alérgenos, conservación de los chocolates, precios de los productos y el estado de tu pedido. ¿Qué necesitas saber?",
  "fuentes": [],
  "modelo": "simulado"
}
```

## GET /pedidos/{pedido_id}

Consultar el estado de un pedido.

Devuelve el estado del pedido según los datos simulados (CH-1001, CH-1002).

Formato incorrecto (ABC) -> 422; formato correcto pero inexistente (CH-9999) -> 404.

**Parametro de ruta**

| Nombre | Regla | Descripcion |
|--------|-------|-------------|
| `pedido_id` | formato `^CH-\d{4}$` | Número del pedido con formato CH-0000. |

**Respuestas**

| Estado | Significado |
|--------|-------------|
| 200 | Respuesta correcta. |
| 404 | El pedido no existe. |
| 422 | Entrada inválida. |

**Pedidos que existen (datos simulados)**

| Pedido | Estado |
|--------|--------|
| `CH-1001` | en tránsito, llega en 2 días hábiles |
| `CH-1002` | entregado |

Cualquier otro pedido da 404.

**Ejemplos**

#### E-05. Un pedido que existe

```
curl -s http://127.0.0.1:8000/pedidos/CH-1001
```

En Windows PowerShell, o si prefieres Python:

```
python -c "import httpx2; r = httpx2.get('http://127.0.0.1:8000/pedidos/CH-1001'); print(r.status_code, r.json())"
```

Respuesta: estado **200**.

```json
{
  "pedido_id": "CH-1001",
  "estado": "en tránsito, llega en 2 días hábiles"
}
```

#### E-06. Un pedido que no existe

```
curl -s http://127.0.0.1:8000/pedidos/CH-9999
```

En Windows PowerShell, o si prefieres Python:

```
python -c "import httpx2; r = httpx2.get('http://127.0.0.1:8000/pedidos/CH-9999'); print(r.status_code, r.json())"
```

Respuesta: estado **404**.

```json
{
  "codigo": "no_encontrado",
  "mensaje": "No existe el pedido CH-9999."
}
```

#### E-07. Un numero de pedido mal formado

```
curl -s http://127.0.0.1:8000/pedidos/1001
```

En Windows PowerShell, o si prefieres Python:

```
python -c "import httpx2; r = httpx2.get('http://127.0.0.1:8000/pedidos/1001'); print(r.status_code, r.json())"
```

Respuesta: estado **422**.

```json
{
  "codigo": "entrada_invalida",
  "mensaje": "La peticion no cumple el formato esperado.",
  "campos": [
    {
      "campo": "pedido_id",
      "problema": "String should match pattern '^CH-\\d{4}$'"
    }
  ]
}
```

## Formato de los errores

Todos los errores tienen la misma forma:

| Campo | Descripcion |
|-------|-------------|
| `codigo` | Código estable del error, por ejemplo entrada_invalida. |
| `mensaje` | Explicación legible del error. |
| `campos` | Detalle por campo, solo en los errores 422. |
