# Comandos Docker (Bloques 37 a 41), en orden de uso

Se ejecutan desde la carpeta del bloque (por ejemplo `D:\DiscoX\GIT\CURSO\src\Bloque_41`), con Docker Desktop en **Engine running**. Los comandos de Docker no necesitan el entorno virtual de Python.

---

## 1. Conceptos

### Imagen y contenedor

```
Dockerfile --(docker build)--> IMAGEN --(docker run)--> CONTENEDOR
```

| | Imagen | Contenedor |
|---|---|---|
| **Qué es** | Paquete cerrado y de solo lectura: sistema base, Python 3.14, librerías y el código de `servicio/`. | Una imagen en ejecución: un proceso aislado que nace de la imagen. |
| **Cambia** | No: es inmutable. Si cambia el código o el Dockerfile, se construye una nueva. | Lo que se escribe dentro se pierde al eliminarlo; eliminarlo no borra la imagen. |
| **Se crea con** | `docker build` | `docker run` (o `docker compose up`) |
| **Se lista con** | `docker images` (Docker Desktop: pestaña Images) | `docker ps -a` (Docker Desktop: pestaña Containers) |
| **Analogía del curso** | El plato preparado y congelado. | El plato servido en la mesa. |

De una misma imagen se pueden crear muchos contenedores.

### Nombres de imágenes y contenedores

| Nombre | Qué es | Cómo se define |
|---|---|---|
| `chocolateria:0.1` | **Imagen**: nombre `chocolateria`, etiqueta (versión) `0.1`. Sin etiqueta Docker pone `:latest`, que no dice qué versión es. | `docker build -t chocolateria:0.1 .` |
| `soporte` | **Contenedor**: solo un nombre para usar en `ps`, `logs`, `exec`, `stop` y `rm` en vez del ID (ej. `816e7e503a20`). No lleva versión. | `docker run --name soporte ...` |
| `chocolateria/api:0.4` y `chocolateria/interfaz:0.1` | **Imágenes** de la composición (Bloques 38 a 41; la API subió a 0.4 en el Bloque 41 con el componente de respaldo). | `image:` en `compose.yaml` |
| `chocolateria-api-1` y `chocolateria-interfaz-1` | **Contenedores** que crea Compose: proyecto, servicio y número. | `name: chocolateria` y `services:` en `compose.yaml` |

En `docker ps` se ven ambos en la misma fila: IMAGE = `chocolateria:0.1`, NAMES = `soporte`. El verificador `verificar_imagen_01.py` (Bloque 37) crea su propio contenedor, `verificacion-imagen`, y lo elimina al terminar.

---

## 2. Un solo contenedor con `docker build` y `docker run` (Bloque 37)

### 2.1 Limpiar lo anterior

Ver los contenedores, en marcha o detenidos (sirve para saber si quedó un `soporte` de una prueba anterior):

```powershell
docker ps -a
```

Eliminar el contenedor `soporte` si existe (`-f` lo fuerza aunque esté en marcha). Libera el nombre y el puerto 8000; si no existe, solo avisa:

```powershell
docker rm -f soporte
```

### 2.2 Construir la imagen

Primero, colocarse en la carpeta del Dockerfile. Si no, falla con `open Dockerfile: no such file or directory`:

```powershell
Set-Location D:\DiscoX\GIT\CURSO\src\Bloque_37
```

`-t` pone nombre:etiqueta; `--progress=plain` muestra cada paso en texto; el punto final es la carpeta actual:

```powershell
docker build --progress=plain -t chocolateria:0.1 .
```

```powershell
docker images chocolateria
```

### 2.3 Arrancar el contenedor

`-d` en segundo plano, `--name` le da el nombre y `-p 8000:8000` conecta el puerto 8000 del PC con el del contenedor. El puerto 8000 debe estar libre (detener antes el uvicorn local):

```powershell
docker run -d --name soporte -p 8000:8000 chocolateria:0.1
```

Con variables de entorno: la imagen se construye **sin secretos**, que se entregan al arrancar. Hay tres formas:

| Forma | Comando | Cuándo |
|---|---|---|
| Valor escrito en el comando | `docker run -d --name soporte -p 8000:8000 -e GEMINI_API_KEY=<clave-falsa> -e ENTORNO=produccion chocolateria:0.1` | Solo con valores falsos, de prueba: el valor queda en el historial de la terminal. |
| Desde un archivo `.env` | `docker run -d --name soporte -p 8000:8000 --env-file D:\DiscoX\GIT\CURSO\.env chocolateria:0.1` | Lo habitual: el secreto no aparece en el comando. |
| Copiar la variable de tu terminal | `docker run -d --name soporte -p 8000:8000 -e GEMINI_API_KEY chocolateria:0.1` | `-e` sin `=valor` toma el valor que ya tiene la terminal. |

> `GOOGLE_API_KEY`: el `.env` del curso también la define (la usan las librerías de Google y LangChain del Módulo 2). El servicio de la Chocolatería lee solo `GEMINI_API_KEY` (`servicio/config.py`), así que en Docker basta con esa.

### 2.4 Comprobar el contenedor

Estado y salud. Al principio dice `health: starting`; a los pocos segundos, `healthy`:

```powershell
docker ps
```

Con qué usuario corre el servicio. Debe decir `uid=10001(app)`, no root (`uid=0`):

```powershell
docker exec soporte id
```

Contenido de `/app` (`-a` incluye ocultos). Solo deben aparecer `requirements.txt` y `servicio`; nada de `.env` ni `.git`:

```powershell
docker exec soporte ls -a /app
```

Configuración completa del contenedor (puertos, salud, variables):

```powershell
docker inspect soporte
```

> ⚠️ `docker inspect` muestra las variables de entorno **con sus valores**, incluida la clave. No compartas su salida.

### 2.5 Conectarse al servicio

**Navegador** (solo GET):

| Dirección | Qué muestra |
|---|---|
| http://127.0.0.1:8000/docs | Documentación interactiva: "Try it out" prueba cada endpoint, incluido `POST /consulta`. |
| http://127.0.0.1:8000/salud | `{"estado":"ok", ...}` |
| http://127.0.0.1:8000/pedidos/CH-1001 | Estado del pedido simulado. |
| http://127.0.0.1:8000/pedidos/ABC | Error 422: formato de pedido inválido. |

**PowerShell:**

```powershell
Invoke-RestMethod http://127.0.0.1:8000/salud
```

```powershell
Invoke-RestMethod http://127.0.0.1:8000/pedidos/CH-1001
```

```powershell
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/consulta -ContentType 'application/json' -Body '{"pregunta":"¿Cuánto demora el despacho?"}'
```

**Registro** (peticiones recibidas y errores):

```powershell
docker logs soporte
```

### 2.6 Detener y limpiar

Detener (el contenedor sigue existiendo):

```powershell
docker stop soporte
```

Eliminar el contenedor detenido (la imagen no se borra):

```powershell
docker rm soporte
```

Confirmar que `soporte` ya no aparece:

```powershell
docker ps -a
```

**Opcional:** borrar la imagen (`rmi` = remove image). Hazlo solo si ya no la necesitas: sin ella no funcionan `docker run` ni `verificar_imagen_01.py`. Libera unos 204 MB. Antes hay que eliminar todo contenedor creado desde ella; si no, Docker responde `image is being used by ... container`:

```powershell
docker rmi chocolateria:0.1
```

```powershell
docker images chocolateria
```

Solo debe aparecer la línea de encabezados. La imagen base `python:3.14-slim` no aparece aparte: sus capas van dentro de la imagen y se liberan al borrarla.

---

## 3. Varios servicios con Docker Compose (Bloques 38 a 41)

`compose.yaml` define dos servicios del proyecto `chocolateria`:

| Servicio | Imagen | Puerto del PC | Qué hace |
|---|---|---|---|
| `api` | `chocolateria/api:0.4` (Dockerfile de la raíz) | 8000 | API FastAPI; lee `GEMINI_API_KEY` y `ENTORNO` del `.env` de la raíz del repositorio (`env_file`), y `MODELO` y `PERMITIR_RESPALDO` de `environment` (Bloque 41). |
| `interfaz` | `chocolateria/interfaz:0.1` (`interfaz/Dockerfile`) | 8080 | Página web que llama a la API por la red de Compose (`http://api:8000`). Arranca cuando la API está sana. |

### 3.1 Validar la composición

No debe imprimir nada:

```powershell
docker compose config --quiet
```

### 3.2 Construir y levantar

Construye las imágenes y levanta los servicios en segundo plano:

```powershell
docker compose up -d --build
```

Igual, pero **espera** a que los controles de salud pasen; falla si no pasan en 120 segundos. Es el que se usa antes de medir (Bloque 40):

```powershell
docker compose up -d --build --wait --wait-timeout 120
```

> Cada cambio en `servicio/` exige `--build`: el código vive dentro de la imagen, y sin reconstruir la composición sigue ejecutando el código anterior.

### 3.3 Comprobar

Los dos servicios deben decir `(healthy)`:

```powershell
docker compose ps
```

```powershell
Invoke-RestMethod http://127.0.0.1:8080/salud
```

```powershell
Invoke-RestMethod http://127.0.0.1:8000/salud
```

Página de la interfaz: http://127.0.0.1:8080

### 3.4 Registros

```powershell
docker compose logs api
```

Sin el prefijo del contenedor, filtrando los errores internos (Bloque 39):

```powershell
docker compose logs --no-log-prefix api | Select-String "error interno"
```

### 3.5 Detener e iniciar un servicio

Detener solo la interfaz (sirve para probar EJE-3 de `verificar_ejecucion.py`):

```powershell
docker compose stop interfaz
```

```powershell
docker compose start interfaz
```

### 3.6 Modo del modelo: simulado, real o respaldo (Bloque 41)

`MODELO` y `PERMITIR_RESPALDO` se leen de la terminal (`${MODELO:-simulado}` y `${PERMITIR_RESPALDO:-0}` en `compose.yaml`). En PowerShell se definen con `$env:` y quedan puestas en esa terminal hasta borrarlas o cerrarla.

| Modo | Comando | `/salud` | Escenarios |
|---|---|---|---|
| Normal (simulado) | `docker compose up -d --wait` | `"modelo_activo": "simulado"` | 14 de 14 |
| Real sin respaldo | `$env:MODELO = "real"; docker compose up -d --wait --wait-timeout 90` | 503, `"modelo_activo": "ninguno"`; la API queda `unhealthy` y `--wait` termina con error | 2 de 14 |
| Real con respaldo | `$env:MODELO = "real"; $env:PERMITIR_RESPALDO = "1"; docker compose up -d --wait --wait-timeout 90` | `"modelo_activo": "respaldo"` | 14 de 14 |

Ver qué modelo atiende:

```powershell
Invoke-RestMethod http://127.0.0.1:8000/salud
```

Volver al modo normal (borra las variables y recrea la API):

```powershell
Remove-Item Env:MODELO, Env:PERMITIR_RESPALDO -ErrorAction SilentlyContinue; docker compose up -d --wait
```

> `docker compose up` recrea la API solo si cambió su entorno. Si cambias las variables y `/salud` no cambia, revisa con `Get-ChildItem Env:MODELO, Env:PERMITIR_RESPALDO` qué tiene la terminal.

### 3.7 Apagar todo

Detiene y elimina los contenedores y la red de la composición (las imágenes se conservan):

```powershell
docker compose down
```

---

## 4. Si algo falla

| Síntoma | Causa probable | Qué hacer |
|---|---|---|
| `failed to connect to the docker API ... dockerDesktopLinuxEngine` | Docker Desktop no está abierto. | Abrir Docker Desktop y esperar a **Engine running**. |
| `open Dockerfile: no such file or directory` | La terminal no está en la carpeta del bloque. | `Set-Location` a la carpeta del bloque. |
| `docker compose up --wait` termina con `unhealthy` | Un servicio no pasa su control de salud. | `docker compose logs api` y revisar la configuración. |
| `port is already allocated` | Otro proceso o contenedor usa el puerto 8000 u 8080. | `docker ps` y detenerlo, o detener el uvicorn local. |
| Los escenarios dan lo mismo después de cambiar el código | La composición usa la imagen anterior. | `docker compose up -d --build --wait`. |
| La API queda `unhealthy` y `/salud` responde 503 `modelo_no_disponible` | Se pidió `MODELO=real` sin `PERMITIR_RESPALDO=1`: el cliente de Gemini no está integrado (Bloque 41). | Es lo esperado. Permitir el respaldo o volver al modo normal (sección 3.6). |
| El respaldo se activa sin pedirlo | La terminal tiene `MODELO` o `PERMITIR_RESPALDO` de una prueba anterior. | `Remove-Item Env:MODELO, Env:PERMITIR_RESPALDO` y recrear con `docker compose up -d --wait`. |
| La interfaz responde 502 `api_no_disponible` | La interfaz no alcanza a la API. | Revisar `API_URL` y que la API esté `healthy`. |
