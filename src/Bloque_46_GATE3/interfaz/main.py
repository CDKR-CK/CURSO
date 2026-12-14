"""Interfaz web del asistente de la CHOCOLATERIA CK (Docker, puerto 8080).

Es una pagina de chat en modo oscuro que reenvia cada pregunta a la API.
Nunca recibe la clave de Gemini ni llama al modelo (decision D-05): solo
conoce la direccion de la API (API_URL) y el nombre del modelo (GEMINI_MODELO).
"""

import html
import json
import os
import urllib.error
import urllib.request

from fastapi import FastAPI, Query
from fastapi.responses import HTMLResponse, JSONResponse

API_URL = os.environ.get("API_URL", "http://api:8000")
GEMINI_MODELO = os.environ.get("GEMINI_MODELO", "gemini-3.5-flash-lite")
# Mayor que la espera maxima de Gemini en la API (15 s), para ver su 503
TIEMPO_MAXIMO = 25

app = FastAPI(title="Interfaz del asistente CHOCOLATERIA CK")

PAGINA = """<!doctype html>
<html lang="es">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Asistente CHOCOLATERIA CK</title>
<style>
  :root { color-scheme: dark; }
  body { background: #121212; color: #e0e0e0; font-family: system-ui, sans-serif;
         max-width: 820px; margin: 32px auto; padding: 0 16px; }
  h1 { color: #d7a86e; margin-bottom: 4px; }
  .sub { color: #9e9e9e; margin-top: 0; }
  .barra { display: flex; gap: 8px; flex-wrap: wrap; margin: 16px 0; }
  input, select { background: #1e1e1e; color: #e0e0e0; border: 1px solid #444;
                  border-radius: 6px; padding: 9px; }
  input { flex: 1; min-width: 240px; }
  button { background: #6b3e1f; color: #fff; border: 0; border-radius: 6px;
           padding: 9px 18px; cursor: pointer; }
  button:disabled { opacity: .5; cursor: wait; }
  .msj { border: 1px solid #333; border-radius: 8px; padding: 12px 14px; margin: 10px 0; }
  .tu { background: #1b1b1b; }
  .bot { background: #1e1e1e; border-left: 4px solid #d7a86e; }
  .error { background: #2a1616; border-left: 4px solid #e57373; }
  .meta { color: #9e9e9e; font-size: .85em; margin-top: 8px; }
  .fuente { background: #3a2a1a; color: #f0c890; border-radius: 4px; padding: 1px 6px;
            margin-right: 4px; font-family: monospace; }
</style>
<h1>Asistente CHOCOLATERIA CK</h1>
<p class="sub">Despachos, devoluciones, alérgenos, conservación, precios y estado de pedidos.</p>
<div class="barra">
  <input id="q" placeholder="Escribe tu pregunta (por ejemplo: ¿Cuál es el plazo para devolver?)" autofocus>
  <select id="modelo" title="Modelo que contesta">
    <option value="real">Gemini (__GEMINI_MODELO__)</option>
    <option value="simulado">Simulado</option>
  </select>
  <button id="b" onclick="preguntar()">Preguntar</button>
</div>
<div id="chat"></div>
<script>
const NOMBRES = {real: "Gemini (__GEMINI_MODELO__)", simulado: "Simulado"};
document.getElementById("q").addEventListener("keydown", e => {
  if (e.key === "Enter") preguntar();
});
function agregar(clase, texto, meta, fuentes) {
  const div = document.createElement("div");
  div.className = "msj " + clase;
  const p = document.createElement("div");
  p.textContent = texto;            // textContent: nunca se interpreta como HTML
  div.appendChild(p);
  if (meta || (fuentes && fuentes.length)) {
    const m = document.createElement("div");
    m.className = "meta";
    if (fuentes && fuentes.length) {
      m.append("Fuentes: ");
      for (const f of fuentes) {
        const s = document.createElement("span");
        s.className = "fuente"; s.textContent = f; m.appendChild(s);
      }
      m.append(" · ");
    }
    m.append(meta || "");
    div.appendChild(m);
  }
  document.getElementById("chat").prepend(div);
}
function mensajeDeError(estado, datos) {
  if (estado === 503) return "El modelo no está disponible en este momento (" +
      (datos.mensaje || "sin detalle") + "). Prueba con el modelo Simulado o inténtalo más tarde.";
  if (estado === 422) return "La pregunta no es válida: " +
      (datos.campos || []).map(c => c.campo + " (" + c.problema + ")").join("; ");
  if (estado === 502) return "No se pudo contactar a la API. ¿Está levantada?";
  return "Error " + estado + ": " + (datos.mensaje || "inesperado");
}
async function preguntar() {
  const q = document.getElementById("q");
  const modelo = document.getElementById("modelo").value;
  const texto = q.value.trim();
  if (!texto) return;
  const boton = document.getElementById("b");
  boton.disabled = true;
  agregar("tu", texto, "Tú · pides " + NOMBRES[modelo]);
  try {
    const r = await fetch("/preguntar?texto=" + encodeURIComponent(texto) +
                          "&modelo=" + modelo);
    const datos = await r.json();
    if (r.ok) {
      agregar("bot", datos.respuesta, "Contestó: " + (NOMBRES[datos.modelo] || datos.modelo),
              datos.fuentes);
    } else {
      agregar("error", mensajeDeError(r.status, datos), "Código " + r.status +
              (datos.codigo ? " · " + datos.codigo : ""));
    }
  } catch (e) {
    agregar("error", "No se pudo contactar a la interfaz.", "");
  } finally {
    boton.disabled = false;
    q.value = ""; q.focus();
  }
}
</script>
</html>"""


@app.get("/", response_class=HTMLResponse)
def inicio():
    return PAGINA.replace("__GEMINI_MODELO__", html.escape(GEMINI_MODELO))


@app.get("/salud")
def salud():
    return {"estado": "ok", "api": API_URL}


@app.get("/preguntar")
def preguntar(texto: str, modelo: str | None = Query(default=None)):
    """Reenvia la pregunta (y el modelo elegido, si viene) a la API, y
    devuelve lo que contesto, incluidos sus errores (422, 503) con el formato
    comun. Sin modelo, la API usa el de su variable MODELO."""
    cuerpo = {"pregunta": texto}
    if modelo:
        cuerpo["modelo"] = modelo
    datos = json.dumps(cuerpo).encode()
    peticion = urllib.request.Request(
        API_URL + "/consulta",
        data=datos,
        headers={"Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(peticion, timeout=TIEMPO_MAXIMO) as r:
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
