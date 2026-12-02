# Asistente CHOCOLATERIA CK

Servicio (API FastAPI) que responde preguntas de clientes sobre despachos,
devoluciones, alérgenos, conservación y precios, citando los documentos que
respaldan cada respuesta ([doc1], [doc2]...), y consulta el estado de pedidos.
Incluye una interfaz web mínima para probarlo. Los datos son simulados.

La solución tiene dos servicios, cada uno con su imagen:

| Servicio | Imagen | Carpeta de construcción | Dirección en tu equipo |
| --- | --- | --- | --- |
| `api` | `chocolateria/api:0.2` | `.` (`Dockerfile`) | http://127.0.0.1:8000 |
| `interfaz` | `chocolateria/interfaz:0.1` | `interfaz/` (`interfaz/Dockerfile`) | http://127.0.0.1:8080 |

Todos los comandos se ejecutan desde la carpeta donde está `compose.yaml`
(`src/Bloque_38` dentro del repositorio).

## Requisitos

- Docker con Compose, con el motor en marcha (en Docker Desktop: "Engine
  running"). Comprueba con `docker compose version`.
- Los puertos **8000** (API) y **8080** (interfaz) libres en tu equipo.
  Para revisarlos:
  - Windows (PowerShell o cmd): `netstat -ano | findstr :8000` y
    `netstat -ano | findstr :8080`. Si no imprime nada, está libre.
  - macOS y Linux: `lsof -i :8000` y `lsof -i :8080`.
  - Contenedores que ya los usan: `docker ps --filter publish=8000`.
- Opcional, solo para los verificadores: Python 3.14 o superior con las
  librerías de `requirements-dev.txt` (`pip install -r requirements-dev.txt`).

## Configuración

La API lee sus variables del archivo `.env` de la **raíz del repositorio**
(dos carpetas arriba de `compose.yaml`, es decir `../../.env`), el mismo que
usan los demás bloques del curso. `compose.yaml` lo indica con `env_file`, así
que no hay que copiarlo a esta carpeta.

1. Si en la raíz del repositorio ya existe `.env`, solo comprueba que tenga
   `GEMINI_API_KEY`.
2. Si no existe, créalo en la raíz copiando el ejemplo de esta carpeta:
   - Windows PowerShell: `Copy-Item .env.example ../../.env`
   - Windows cmd: `copy .env.example ..\..\.env`
   - macOS y Linux: `cp .env.example ../../.env`
3. Completa los valores en ese `.env`. No se sube a git (está en
   `.gitignore`) ni entra a la imagen: llega al contenedor solo al arrancarlo.

Si el archivo no existe, la solución arranca igual y `/salud` dice
`"modelo": "sin clave"`.

Variables que lee la API:

- `GEMINI_API_KEY` (**secreto**, opcional): clave de la API de Gemini; cada
  persona genera la suya en Google AI Studio. Puede quedar vacía: el servicio
  arranca igual y `/salud` dice `"modelo": "sin clave"`. Nunca la escribas en
  otro archivo que no sea `.env`.
- `ENTORNO` (configuración, opcional): `desarrollo` o `produccion`. Si falta,
  vale `desarrollo`.

La interfaz recibe `API_URL` directamente en `compose.yaml`
(`http://api:8000`): no es un secreto y no hay que configurarla.

## Cómo arrancar

    docker compose up -d --build

La primera vez descarga `python:3.14-slim` y construye las dos imágenes (unos
minutos). La interfaz arranca solo cuando la API está sana. Cuando termine, la
solución queda en estas direcciones:

- API: http://127.0.0.1:8000 (documentación interactiva en
  http://127.0.0.1:8000/docs)
- Interfaz web: http://127.0.0.1:8080

## Cómo comprobar que funciona

1. `docker compose ps` debe mostrar `api` e `interfaz` con estado
   `Up ... (healthy)`. Si dice `(health: starting)`, espera unos segundos y
   repite.
2. Abre http://127.0.0.1:8000/salud: debe responder
   `{"estado":"ok","entorno":"desarrollo","modelo":"sin clave"}`
   (`"modelo":"configurado"` si definiste `GEMINI_API_KEY`).
3. Abre http://127.0.0.1:8080, escribe "¿Cuánto demora un despacho a
   Santiago?" y pulsa Preguntar: debe aparecer una respuesta que cita
   `[doc1]`, con `"fuentes": ["[doc1]"]`.
4. Abre http://127.0.0.1:8000/pedidos/CH-1001: debe decir que el pedido está
   en tránsito.
5. Opcional, con Python y `requirements-dev.txt` instalados:
   - `python verificar_stack.py`: levanta la composición, ejecuta siete
     comprobaciones (incluida la tabla de 15 casos de `casos_01.py` contra la
     API), la apaga y termina con "7 de 7 comprobaciones cumplidas". Necesita
     los puertos 8000 y 8080 libres: ejecútalo con la solución detenida.
   - `python buscar_secretos.py chocolateria/api:0.2`: revisa que no haya
     secretos en los archivos ni en la imagen y termina con "5 de 5
     comprobaciones cumplidas".
   - `python verificar_dockerfile_01.py` y
     `python verificar_dockerfile_01.py interfaz/Dockerfile`: cada uno termina
     con "7 de 7 reglas cumplidas".

## Cómo detener

    docker compose down

Detiene y elimina los contenedores y la red de la composición; las imágenes
quedan para la próxima vez. Para borrar también las imágenes:
`docker compose down --rmi all`.

## Problemas frecuentes

- **`Bind for 0.0.0.0:8000 failed: port is already allocated`** o
  **`address already in use`**: otro programa o contenedor usa el puerto.
  Detenlo (`docker ps` para verlo y `docker stop NOMBRE`) o cambia el número
  de la izquierda en `ports` de `compose.yaml` (por ejemplo `"8001:8000"`).
- **`Cannot connect to the Docker daemon`** o **`error during connect`**:
  Docker Desktop no está en marcha. Ábrelo y espera "Engine running".
- **`/salud` dice "sin clave"**: es normal si `GEMINI_API_KEY` está vacía en
  `.env`. Si la completaste, recrea los contenedores con
  `docker compose up -d` (las variables se fijan al crear el contenedor).
- **La interfaz responde 502 `api_no_disponible`**: la API no está
  disponible. Revisa `docker compose ps` y `docker compose logs api`.
- **La interfaz responde 404 a toda pregunta**: `API_URL` apunta a
  `localhost`; dentro de un contenedor debe ser el nombre del servicio,
  `http://api:8000`.
- **`failed to compute cache key ... not found`** al construir: falta un
  archivo en la carpeta de construcción; revisa `git status --short`.
- **Nunca ejecutes `docker compose config` sin `--quiet`** con una clave real
  en `.env`: imprime los secretos en texto plano. Para validar usa
  `docker compose config --quiet` (no imprime nada si está bien).

## Verificación cruzada

El registro de la revisión de un par está en `docs/verificacion_cruzada.md`.
La entrega completa se comprueba con `python verificar_entrega.py`.
