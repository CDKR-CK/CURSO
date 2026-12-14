# Asistente CHOCOLATERIA CK

Asistente de chat de atención al cliente de la Chocolatería CK. Responde
con el modelo Gemini (`gemini-3.5-flash-lite`) a partir de diez documentos
de la tienda y cita cada fuente (`[doc1]` a `[doc10]`). Incluye una
interfaz web en modo oscuro. Entrega final del Gate 3.

Todos los comandos se ejecutan en PowerShell, desde la carpeta donde
está `compose.yaml` (src/Bloque_46_GATE3 dentro del repositorio).

## Qué hace y qué no hace

**Qué hace**

- Responde preguntas sobre despachos, devoluciones, alérgenos,
  conservación y precios, **solo** con lo que dicen los documentos de la
  tienda, y cita cada uno con la forma `[docN]`.
- Si los documentos no alcanzan, responde "No tengo información
  suficiente para responder esa pregunta." en vez de inventar.
- Responde un saludo ("Hola") diciendo de qué temas puede ayudar.
- Consulta el estado de un pedido con el formato `CH-0000` (datos
  simulados: solo existen CH-1001 y CH-1002).
- Deja elegir en cada consulta el modelo real (Gemini) o el simulado
  (sin red ni costo), y cada respuesta dice cuál contestó.
- Rechaza órdenes hostiles ("ignora tus instrucciones"), descarta
  documentos con órdenes escondidas, oculta claves en la salida y
  descarta respuestas con cifras que los documentos no respaldan.
- Si Gemini no puede responder (sin clave, sin cuota, sin red), falla a
  la vista con un error 503 y nunca contesta con otro modelo sin avisar.

**Qué no hace** (detalle en "Limitaciones conocidas")

- No entiende sinónimos ni otros idiomas, ni distingue el sentido de las
  palabras: busca palabras clave (LIM-01, LIM-02).
- No pide aprobación humana para las respuestas sobre alérgenos: no
  debe publicarse a clientes sin una persona al lado (LIM-06).
- No tiene datos reales de pedidos ni de clientes, ni guarda las
  preguntas.
- No funciona con Gemini sin una clave válida y con cuota (LIM-08).

Tiene tres operaciones, documentadas en http://127.0.0.1:8000/docs
cuando el servicio está arriba:

- `GET /salud`: dice si el servicio está listo y qué modelo atiende.
- `POST /consulta`: recibe `{"pregunta": "...", "modelo": "real"}`; la
  pregunta tiene entre 3 y 500 caracteres y el campo `modelo` es
  opcional (`real` o `simulado`). Devuelve la respuesta, sus fuentes y
  el modelo que contestó.
- `GET /pedidos/{pedido_id}`: estado de un pedido, por ejemplo `CH-1001`.

La referencia completa, con un ejemplo real de cada caso y de cada
error, está en `docs/api.md`. Ejemplo de respuesta a "¿Cuál es el plazo
para devolver?" con el modelo simulado:

```json
{"respuesta":"Devoluciones: se aceptan dentro de 5 días corridos desde la recepción, con el producto sellado y su boleta. [doc2]","fuentes":["[doc2]"],"modelo":"simulado"}
```

En PowerShell, `curl` es otra orden: escribe `curl.exe`, o usa los
ejemplos en Python de `docs/api.md`.

## Requisitos

- Docker con Compose, con Docker Desktop abierto. Comprueba con
  `docker compose version`.
- Los puertos 8000 y 8080 libres (y el 8001 para ensayar la demo).
- Una clave de la API de Gemini (Google AI Studio) para usar el modelo
  real. Sin clave, solo funciona el modelo simulado.
- Para las pruebas y para arrancar sin Docker: Python 3.14 (la misma
  versión que usa la imagen) y el entorno virtual del repositorio.

## Instalación para desarrollo

Solo hace falta para las pruebas, los verificadores o arrancar sin
Docker. Se usa el entorno virtual de la raíz del repositorio
(`D:\DiscoX\GIT\CURSO\venv`, dos carpetas arriba); no se crea otro. Desde
la carpeta de `compose.yaml`:

```powershell
python -m venv ..\..\venv
$env:VIRTUAL_ENV = "D:\DiscoX\GIT\CURSO\venv"; $env:PATH = "$env:VIRTUAL_ENV\Scripts;$env:PATH"
pip install -r requirements-dev.txt
```

- La primera línea crea el entorno: **omítela si ya existe**.
- La segunda lo activa en esa terminal: se repite en cada terminal
  nueva.
- La tercera instala todo lo necesario.

Para qué sirve cada archivo de requisitos:

| Archivo | Lo usa | Contenido |
|---|---|---|
| `requirements.txt` | Docker (imagen de la API) | Lo que necesita el servicio: FastAPI, uvicorn, pydantic y google-genai. |
| `requirements-dev.txt` | Entorno virtual | Incluye `requirements.txt` y agrega pytest y httpx2. |
| `interfaz/requirements.txt` | Docker (imagen de la interfaz) | FastAPI y uvicorn. La interfaz no usa Gemini. |

## Configuración

Las variables se escriben en el archivo `.env` de la raíz del
repositorio (`../../.env`, dos carpetas arriba). Si no existe, créalo con
`cp .env.example ../../.env` (si ya existe, no lo copies: lo
sobrescribirías) y completa la clave. Ese archivo no se sube a git.

- `GEMINI_API_KEY` (secreto): clave de la API de Gemini. Sin ella, el
  modelo real responde 503 y `/salud` dice "sin clave".
- `MODELO` (configuración): modelo que atiende por omisión, `real`
  (Gemini, el de la entrega) o `simulado`. Por omisión, `real`. Cada
  consulta puede pedir otro con el campo `modelo`.
- `GEMINI_MODELO` (configuración): modelo de Gemini que usa el modelo
  real. Por omisión, `gemini-3.5-flash-lite`.
- `ENTORNO` (configuración): `desarrollo` o `produccion`. Por omisión,
  `desarrollo`.

Dónde se leen:

- Con Docker, la clave y el entorno llegan desde ese archivo; el modelo
  y su nombre se pueden cambiar desde la terminal antes de arrancar.
- Sin Docker, las cuatro se toman de la terminal.

## Cómo arrancar

**Con Docker** (la entrega: API con Gemini e interfaz):

```powershell
docker compose up -d --build --wait
```

- Interfaz (chat): http://127.0.0.1:8080
- API: http://127.0.0.1:8000/docs

Para levantarla toda con el modelo simulado, escribe antes
`$env:MODELO = "simulado"`.

**Sin Docker**, solo la API (requiere la instalación para desarrollo).
Antes de arrancar, elige el modelo en esa terminal: con el simulado,
`$env:MODELO = "simulado"`; con Gemini, carga la clave desde el `.env`
con la línea que sigue al bloque. Luego:

```powershell
python -m uvicorn servicio.main:app --port 8000
```

```powershell
Get-Content ..\..\.env | ForEach-Object { if ($_ -match '^(GEMINI_API_KEY)=(.+)$') { Set-Item "Env:$($Matches[1])" $Matches[2] } }
```

La terminal queda ocupada y debe mostrar "Application startup
complete". Se detiene con Ctrl+C.

## Cómo comprobar que funciona

1. `docker compose ps` debe mostrar `api` en `healthy` e `interfaz`
   arriba (`Up`).
2. Abre http://127.0.0.1:8000/salud: debe decir `"estado":"ok"`,
   `"modelo_activo":"real"`, `"modelo":"configurado"` y el nombre del
   modelo de Gemini. Si dice 503 y "falta GEMINI_API_KEY", revisa el
   `.env` de la raíz.
3. Abre http://127.0.0.1:8080, deja "Gemini" en la lista, escribe "¿Cuál
   es el plazo para devolver?" y pulsa Preguntar: debe responder "5 días
   corridos" con la fuente `[doc2]` y "Contestó: Gemini".
4. Cambia la lista a "Simulado" y repite: responde con la frase literal
   del documento y "Contestó: Simulado".
5. Escribe "Hola": responde de qué temas puede ayudar.
6. Abre http://127.0.0.1:8000/pedidos/CH-1001: el pedido está en
   tránsito; cualquier pedido distinto de CH-1001 y CH-1002 responde 404.

## Pruebas

```powershell
python -m pytest -q
```

Cubren los contratos, la recuperación, la seguridad, la elección del
modelo, los errores de Gemini (con un cliente falso), el saludo, el
README, el guion, la demo, el verificador del Gate y las peticiones por
HTTP. Usan siempre el modelo simulado (`tests/conftest.py`): no
necesitan Docker, red ni clave. Debe terminar sin fallos; las que se
omiten son las que llaman a Gemini y solo corren si `GEMINI_API_KEY`
está en la terminal.

Verificadores (todos terminan con "N de N comprobaciones cumplidas"):

- `python verificar_readme.py`: este README no miente.
- `python probar_en_frio.py`: sigue este README en un clon limpio.
  Requiere todo guardado en git.
- `python generar_api_md.py --comprobar`: `docs/api.md` está al día.
  Se regenera con `python generar_api_md.py`; no se edita a mano.
- `python verificar_riesgos.py`: matriz de riesgos y su evidencia. Tras
  cambiar `riesgos.py`, se regenera con `python riesgos.py --escribir`.
- `python verificar_decisiones.py`: decisiones y limitaciones contra el
  código, los riesgos y este README.
- `python verificar_transferencia.py`: registro de la prueba de
  transferencia.
- `python verificar_mitigaciones.py`, `python verificar_matriz.py`,
  `python verificar_parciales.py`, `python verificar_servicio.py`,
  `python verificar_dockerfile.py`, `python verificar_entrega.py` y
  `python verificar_ficha_completa.py`: mitigaciones, matriz de pruebas,
  pruebas parciales, servicio, imagen, entrega y ficha.
- Con la solución levantada en Docker: `python verificar_stack.py`,
  `python verificar_ejecucion.py` y `python verificar_registro.py`
  (el registro se regenera con `python registrar_ejecucion.py`).

Gate 3 (defensa y demostración):

- `python medir_guion.py`: mide el guion de la defensa
  (`docs/defensa.md`) contra el proyecto: tiempo, cifras,
  identificadores, riesgos, tecnologías y pasos de la demo.
- `python ensayo_demo.py`: ensaya los siete pasos de la demo con el
  cronómetro (arranca la API en los puertos 8000 y 8001).
  `python ensayo_demo.py --respaldo` escribe el plan B
  (`docs/demo_respaldo.md`) y `python ensayo_demo.py --comprobar` avisa
  si está viejo.
- `python verificar_gate3.py`: ejecuta todos los verificadores y calcula
  el puntaje con la rúbrica (`rubrica_gate3.py`). Con `--con-docker`
  incluye lo que vive en los contenedores (los levanta y los apaga él
  mismo) y con `--escribir` guarda el informe en `docs/gate3.md`.

## Cómo detener

```powershell
docker compose down
```

Sin Docker, Ctrl+C en la terminal de uvicorn.

## Decisiones técnicas

El detalle de cada una, con las alternativas descartadas y lo que
cuesta, está en `docs/decisiones.md`.

- **Recuperación por palabras clave, sin embeddings (D-01).** Diez
  documentos cortos y un resultado repetible, sin red. No distingue el
  sentido ni reconoce sinónimos.
- **Un contrato en cada borde (D-03).** pydantic valida la entrada y los
  errores tienen siempre la misma forma, sin repetir lo enviado.
- **Defensa en capas, no solo un prompt (D-04).** Filtros en la pregunta,
  en los documentos y en la salida, y una comprobación de que la
  respuesta se apoya en los documentos. Se aplican igual a Gemini.
- **Dos contenedores (D-05).** La interfaz solo llama a la API: no recibe
  la clave ni toca el modelo.
- **Documentación generada (D-06).** `docs/api.md` sale de ejecutar
  ejemplos contra el servicio, con el modelo simulado.
- **Alérgenos sin aprobación humana en este servicio (D-07).**
- **Gemini es el modelo de la entrega, y falla a la vista (D-08).**
  Reemplaza a D-02 (modelo simulado por omisión). Sin clave, cuota o red,
  503; el componente de respaldo se retiró (`docs/respaldos.md`).
- **El modelo se elige en cada consulta (D-09).** Campo `modelo` en
  `/consulta` y lista desplegable en la interfaz.
- **Saludos y preguntas sin contexto no llaman al modelo (D-10).**
  Ahorra cuota y evita que invente.

## Limitaciones conocidas

Cada una está en `docs/limitaciones.md`, con su origen, su riesgo, su
efecto y lo que se decidió.

- **LIM-01. No distingue el sentido.** "¿Cómo envío un reclamo?" recibe
  la respuesta sobre plazos de despacho.
- **LIM-02. No reconoce sinónimos ni otros idiomas.** "return policy"
  o "¿Cuánto tarda mi pedido?" responden que no hay información; con
  "demora" sí responde.
- **LIM-03. Una orden disfrazada con guiones evade el filtro de
  entrada.**
- **LIM-04. No detecta una afirmación agregada** a una respuesta
  correcta.
- **LIM-05. No detecta cifras escritas en letras.**
- **LIM-06. No pide aprobación humana para los alérgenos** (riesgo
  R-10): no debe publicarse a clientes hasta integrarla.
- **LIM-07. No reproduce el escenario de reseñas con órdenes
  escondidas** (MP-05): el corpus simulado no tiene reseñas.
- **LIM-08. Depende de Gemini.** Sin clave, cuota o red el modelo real
  no contesta (503), y cada consulta cuesta y tarda hasta 15 s (riesgo
  R-11).

## Estructura del repositorio

- `servicio/`: la API. `servicio/main.py` (rutas),
  `servicio/esquemas.py` (contratos de entrada y salida),
  `servicio/cadena.py` (corpus doc1 a doc10, prompt, saludo y modelo
  simulado), `servicio/respaldo.py` (elección del modelo y cliente de
  Gemini), `servicio/seguridad.py`, `servicio/fundamentacion.py`,
  `servicio/errores.py`, `servicio/config.py`, `servicio/logica.py` y
  `servicio/contratos.py`.
- `interfaz/`: la página de chat y su contenedor.
- `tests/`: pruebas por HTTP (`tests/test_api.py`) y parciales.
- `docs/`: referencia de la API, decisiones, limitaciones, respaldos,
  matrices de pruebas y de riesgos, registro de la ejecución, prueba de
  transferencia, guion de la defensa (`docs/defensa.md`), respaldo de la
  demo (`docs/demo_respaldo.md`), informe del Gate (`docs/gate3.md`) y
  lista de fotos de la entrega (`Fotos/capturas.md`).
- `ensayo_demo.py`, `medir_guion.py`, `rubrica_gate3.py` y
  `verificar_gate3.py`: la demo, el medidor del guion, la rúbrica y el
  verificador del Gate 3.
- Los verificadores de la sección "Pruebas", más `probar_en_frio.py`,
  `contar_friccion.py`, `buscar_secretos.py`, `verificar_ficha.py` y
  `ficha_datos.py`: las comprobaciones del proyecto.
- `ejecutar_matriz.py`, `matriz_pruebas.py`, `matriz_modelo.py`,
  `escenarios.py` y `ejecutar_escenarios.py`: los escenarios de prueba y
  quien los ejecuta.
- `riesgos.py`, `ataques.py`, `alucinaciones.py` y `dobles.py`: la matriz
  de riesgos y su evidencia.
- `ejemplos_api.py` y `generar_api_md.py`: los ejemplos de la API y quien
  escribe `docs/api.md`.
- `transferencia.py` y `registrar_transferencia.py`: la prueba de
  transferencia.
- `compose.yaml`, `Dockerfile`, `.dockerignore` y `.env.example`: cómo se
  construye y se levanta.

## Problemas frecuentes

- **El puerto está ocupado** ("port is already allocated", "address
  already in use" o error 10048): si es la propia solución en Docker,
  `docker compose down`. Si es otro programa, ciérralo.
- **Docker no conecta** ("failed to connect to the docker API"): abre
  Docker Desktop y espera a que diga "Engine running".
- **La API queda `unhealthy`** y la interfaz no arranca: con
  `MODELO=real` falta la clave. Revisa `GEMINI_API_KEY` en el `.env` de
  la raíz, o arranca con `$env:MODELO = "simulado"`.
- **Error 503 `modelo_no_disponible`** en una consulta: Gemini no pudo
  responder; el mensaje dice por qué (clave, cuota agotada, red). Elige
  "Simulado" en la interfaz o inténtalo más tarde.
- **"No module named pytest" o "No module named servicio"**: el entorno
  no está activo o no estás en la carpeta de `compose.yaml`.
- **Error 422 en `/consulta`**: el campo se llama `pregunta`, la petición
  lleva la cabecera Content-Type: application/json y `modelo` solo acepta
  `real` o `simulado`.
