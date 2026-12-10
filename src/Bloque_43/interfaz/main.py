import json
import os
import urllib.error
import urllib.request

from fastapi import FastAPI
from fastapi.responses import HTMLResponse, JSONResponse

API_URL = os.environ.get("API_URL", "http://api:8000")
app = FastAPI(title="Interfaz del asistente CHOCOLATERIA CK")

PAGINA = """<!doctype html>
<html lang="es">
<meta charset="utf-8">
<title>Asistente CHOCOLATERIA CK</title>
<style>
  body { background: #121212; color: #e0e0e0; font-family: system-ui, sans-serif;
         max-width: 760px; margin: 40px auto; padding: 0 16px; }
  h1 { color: #d7a86e; }
  input { background: #1e1e1e; color: #e0e0e0; border: 1px solid #444;
          padding: 8px; width: 70%; }
  button { background: #6b3e1f; color: #fff; border: 0; padding: 9px 16px; cursor: pointer; }
  pre { background: #1e1e1e; border: 1px solid #333; padding: 12px;
        white-space: pre-wrap; min-height: 2em; }
</style>
<h1>Asistente CHOCOLATERIA CK</h1>
<input id="q" placeholder="Escribe tu pregunta" autofocus>
<button onclick="preguntar()">Preguntar</button>
<pre id="r"></pre>
<script>
document.getElementById("q").addEventListener("keydown", e => {
  if (e.key === "Enter") preguntar();
});
async function preguntar() {
  const q = encodeURIComponent(document.getElementById("q").value);
  const r = await fetch("/preguntar?texto=" + q);
  document.getElementById("r").textContent =
    JSON.stringify(await r.json(), null, 2);
}
</script>
</html>"""


@app.get("/", response_class=HTMLResponse)
def inicio():
    return PAGINA


@app.get("/salud")
def salud():
    return {"estado": "ok", "api": API_URL}


@app.get("/preguntar")
def preguntar(texto: str):
    """Reenvia la pregunta a la API y devuelve lo que contesto, incluidos sus errores."""
    datos = json.dumps({"pregunta": texto}).encode()
    peticion = urllib.request.Request(
        API_URL + "/consulta",
        data=datos,
        headers={"Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(peticion, timeout=5) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        return JSONResponse(json.loads(e.read()), status_code=e.code)
    except OSError:
        # La API no esta disponible: error previsto, con el formato comun
        return JSONResponse(
            {
                "codigo": "api_no_disponible",
                "mensaje": "No se pudo contactar a la API.",
            },
            status_code=502,
        )
