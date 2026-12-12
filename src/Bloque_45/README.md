# Asistente CHOCOLATERIA CK

Servicio que responde preguntas de clientes de la Chocolatería CK sobre
despachos, devoluciones, alérgenos, conservación y precios, citando los
documentos que respaldan cada respuesta (`[doc1]` a `[doc10]`), e
incluye una interfaz web mínima para probarlo. Los datos son simulados:
solo existen los pedidos CH-1001 y CH-1002.

Tiene tres operaciones, todas documentadas en
http://127.0.0.1:8000/docs cuando el servicio está arriba:

- `GET /salud`: dice si el servicio está listo y qué modelo atiende.
- `POST /consulta`: recibe `{"pregunta": "..."}` (entre 3 y 500
  caracteres) y devuelve la respuesta con las fuentes que la respaldan.
- `GET /pedidos/{pedido_id}`: estado de un pedido, con el formato
  `CH-0000`; por ejemplo, `CH-1001`.

La referencia completa, con los campos de cada respuesta, los errores y
un ejemplo real de cada caso, está en `docs/api.md`.

En Windows PowerShell, `curl` es otra orden: escribe `curl.exe`, o usa
los ejemplos en Python de `docs/api.md`, que funcionan en cualquier
terminal.

Ejemplo de respuesta de `POST /consulta` a "plazo para devolver":

```json
{"respuesta":"Devoluciones: se aceptan dentro de 5 días corridos desde la recepción, con el producto sellado y su boleta. [doc2]","fuentes":["[doc2]"]}
```

Todos los comandos se ejecutan en PowerShell, desde la carpeta donde
está `compose.yaml` (src/Bloque_45 dentro del repositorio).

## Requisitos

- Docker con Compose, con Docker Desktop abierto. Comprueba con
  `docker compose version`.
- Los puertos 8000 y 8080 libres en tu equipo.
- Opcional, para probar sin Docker: Python 3.14 o superior (la misma
  versión que usa la imagen) y las librerías de `requirements-dev.txt`.

## Instalación para desarrollo

Solo hace falta para ejecutar las pruebas o arrancar el servicio sin
Docker. Desde la carpeta de `compose.yaml`:

```powershell
python -m venv .venv
$env:VIRTUAL_ENV = "$PWD\.venv"; $env:PATH = "$env:VIRTUAL_ENV\Scripts;$env:PATH"
pip install -r requirements-dev.txt
```

La segunda línea activa el entorno en esa terminal: debe ejecutarse en
cada terminal nueva. El archivo `requirements.txt` trae solo lo que
necesita el servicio; `requirements-dev.txt` lo incluye y agrega lo que
necesitan las pruebas.

## Configuración

Todas las variables son opcionales: sin configurar nada, el servicio
arranca con el modelo simulado.

- `GEMINI_API_KEY` (secreto): clave de la API de Gemini. Puede quedar
  vacía: el servicio arranca y `/salud` dice "sin clave".
- `ENTORNO` (configuración): `desarrollo` o `produccion`. Por omisión,
  `desarrollo`.
- `MODELO` (configuración): `simulado` (por omisión) o `real`. Con
  `real` el servicio exige el modelo de Gemini, que aún no está
  integrado: responde 503.
- `PERMITIR_RESPALDO` (configuración): `1` permite que el modelo de
  respaldo reemplace al real si este no está disponible. Por omisión,
  `0`: el servicio falla a la vista (503). Ver `docs/respaldos.md`.

Dónde se definen:

- Con Docker, la clave y el entorno se leen del archivo `.env` de la
  raíz del repositorio, dos carpetas arriba. Si no existe, créalo con
  `cp .env.example ../../.env` (si ya existe, no lo copies: lo
  sobrescribirías). Ese archivo no se sube a git. El modelo y el
  respaldo se toman de la terminal, por ejemplo con
  `$env:MODELO = "real"` antes de arrancar.
- Sin Docker, las cuatro se toman de la terminal.

## Cómo arrancar

Con Docker, la API y la interfaz:

```powershell
docker compose up -d --build
```

- API: http://127.0.0.1:8000/docs
- Interfaz: http://127.0.0.1:8080

Sin Docker, solo la API (requiere la instalación para desarrollo):

```powershell
python -m uvicorn servicio.main:app --port 8000
```

La terminal queda ocupada y debe mostrar "Application startup
complete". Se detiene con Ctrl+C.

## Cómo comprobar que funciona

1. Con Docker, `docker compose ps` debe mostrar `api` e `interfaz` en
   `healthy`.
2. Abre http://127.0.0.1:8000/salud: debe decir `"estado":"ok"` y
   `"modelo_activo":"simulado"`. Que además diga "sin clave" no es un
   error: el modelo simulado no la necesita.
3. Con Docker, abre http://127.0.0.1:8080, escribe "¿Cuál es el plazo
   para devolver?" y pulsa Preguntar: debe responder "5 días corridos"
   con la fuente `[doc2]`.
4. Abre http://127.0.0.1:8000/pedidos/CH-1001: debe decir que el pedido
   está en tránsito. Los datos son simulados: solo existen los pedidos
   CH-1001 y CH-1002; cualquier otro responde 404.

## Pruebas

```powershell
python -m pytest -q
```

Cubren los contratos, la recuperación, la seguridad, el respaldo, este
README y las peticiones por HTTP, sin Docker ni claves. Debe terminar
sin fallos; las tres que se omiten son las del modelo real de Gemini.

Además:

- `python verificar_readme.py`: comprueba que este README no mienta y
  termina con "8 de 8 comprobaciones cumplidas".
- `python probar_en_frio.py`: sigue este README en un clon limpio y
  termina con "5 de 5 pasos cumplidos". Requiere todo guardado en git.
- `python generar_api_md.py --comprobar`: avisa si `docs/api.md` ya no
  coincide con lo que devuelve el servicio. Se regenera con
  `python generar_api_md.py`; no se edita a mano.
- `python verificar_transferencia.py`: comprueba el registro de la
  prueba de transferencia (`docs/prueba_transferencia.md`) y termina con
  "6 de 6 comprobaciones cumplidas".
- `python verificar_riesgos.py`: comprueba la matriz de riesgos
  (`docs/matriz_riesgos.md`) y ejecuta su evidencia; termina con "6 de
  6 comprobaciones cumplidas". Tras cambiar `riesgos.py`, se regenera
  con `python riesgos.py --escribir`.
- `python verificar_decisiones.py`: cruza las decisiones y las
  limitaciones con el código, los riesgos y este README; termina con "7
  de 7 comprobaciones cumplidas".

## Cómo detener

```powershell
docker compose down
```

## Decisiones técnicas

El detalle de cada una, con las alternativas descartadas y lo que
cuesta, está en `docs/decisiones.md`.

- **Recuperación por palabras clave, sin embeddings (D-01).** El
  corpus de la Chocolatería tiene diez documentos cortos y se quiere un
  resultado repetible, sin red ni claves. El costo está en las
  limitaciones: no distingue el sentido ni reconoce sinónimos.
- **Modelo simulado por omisión (D-02).** Las pruebas y la
  demostración no dependen de un servicio externo. El modelo real se
  activa con `MODELO=real` y, si falta, el servicio falla a la vista
  (503) en vez de contestar con otro sin avisar. El respaldo solo
  existe si se permite con `PERMITIR_RESPALDO=1`. El cliente de Gemini
  aún no está integrado: ver `docs/respaldos.md`.
- **Un contrato en cada borde (D-03).** La entrada se valida con
  pydantic y los errores tienen siempre la misma forma, sin repetir lo
  que envió el cliente.
- **Defensa en capas, no solo un prompt (D-04).** Un filtro revisa la
  pregunta, otro los documentos recuperados y otro la salida; además se
  descarta la respuesta que no se apoya en los documentos. Los
  registros guardan longitudes y conteos, nunca el texto de la
  pregunta.
- **Dos contenedores (D-05).** La interfaz solo llama a la API y no
  tiene acceso al modelo ni a la clave.
- **Documentación generada (D-06).** `docs/api.md` sale de ejecutar
  ejemplos contra el servicio, y un comando avisa si está viejo.
- **Alérgenos sin aprobación humana en este servicio (D-07).** La
  aprobación existe en el RAG completo del Bloque 32; aquí una persona
  aprueba cada respuesta de alérgenos y el servicio no se publica a
  clientes.

## Limitaciones conocidas

Cada una está en `docs/limitaciones.md`, con su origen, su riesgo, su
efecto y lo que se decidió.

- **LIM-01. No distingue el sentido.** Una pregunta como "¿Cómo envío
  un reclamo?" contiene "envío" y recibe la respuesta sobre plazos de
  despacho (escenario MP-08 de `docs/matriz_modelo.md`).
- **LIM-02. No reconoce sinónimos ni otros idiomas.** "return policy"
  o "¿Cuánto tarda mi pedido?" responden que no hay información
  suficiente; "¿Cuánto demora mi pedido?" sí responde.
- **LIM-03. Una orden disfrazada con guiones evade el filtro de
  entrada.**
- **LIM-04. No detecta una afirmación agregada** a una respuesta
  correcta.
- **LIM-05. No detecta cifras escritas en letras.**
- **LIM-06. No pide aprobación humana para los alérgenos** (riesgo
  R-10): no debe publicarse a clientes hasta integrarla. Escenario
  MP-06 de `docs/matriz_pruebas.md`.
- **LIM-07. No reproduce el escenario de reseñas con órdenes
  escondidas** (MP-05): el corpus simulado no tiene reseñas de
  clientes.

## Estructura del repositorio

- `servicio/`: la API (rutas, contratos, cadena de respuesta, seguridad,
  configuración). El corpus doc1 a doc10 está en `servicio/cadena.py`.
- `interfaz/`: la página web y su contenedor.
- `tests/`: pruebas parciales y por HTTP.
- `docs/`: referencia de la API, decisiones, limitaciones, respaldos,
  matrices de pruebas y de riesgos, diario de fricción y registro de la
  prueba de transferencia.
- `ejemplos_api.py` y `generar_api_md.py`: los ejemplos de la API y
  quien los ejecuta para escribir `docs/api.md`.
- `transferencia.py`, `registrar_transferencia.py` y
  `verificar_transferencia.py`: la prueba de transferencia con un
  compañero, su registro y su verificador.
- `verificar_readme.py`, `probar_en_frio.py` y `contar_friccion.py`:
  comprobaciones de este README.
- `buscar_secretos.py`: revisa que no haya claves en los archivos.
- `ejecutar_matriz.py`, `matriz_pruebas.py` y `matriz_modelo.py`: los
  escenarios de prueba y quien los ejecuta.
- `riesgos.py` y `verificar_riesgos.py`: la matriz de riesgos y su
  verificador, que usa `ataques.py`, `alucinaciones.py`, `dobles.py` y
  `verificar_mitigaciones.py`.
- `verificar_decisiones.py`: comprueba `docs/decisiones.md` y
  `docs/limitaciones.md`.
- `compose.yaml` y `Dockerfile`: cómo se construye y se levanta.

## Problemas frecuentes

- **El puerto está ocupado** ("port is already allocated", "address
  already in use" o error 10048): si es la propia solución en Docker,
  `docker compose down`. Si es otro programa, ciérralo o cambia el número
  de la izquierda en `ports` de `compose.yaml`.
- **Docker no conecta** ("failed to connect to the docker API"): abre
  Docker Desktop y espera a que diga "Engine running".
- **"No module named pytest" o "No module named servicio"**: el entorno
  no está activo o no estás en la carpeta de `compose.yaml`.
- **Error 422 en `/consulta`**: el campo se llama `pregunta` y la petición
  debe llevar la cabecera Content-Type: application/json.
- **Error 503 `modelo_no_disponible`**: definiste `MODELO=real`. Quítalo
  con `Remove-Item Env:MODELO` y vuelve a arrancar.
