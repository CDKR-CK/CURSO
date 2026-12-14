# DOCKER: imagen de la API de la CHOCOLATERIA CK (servicio FastAPI + Gemini).
# Instala requirements.txt (incluye google-genai). Se construye SIN secretos:
# GEMINI_API_KEY llega al arrancar el contenedor (compose.yaml la toma del .env
# de la raiz del repositorio); MODELO y GEMINI_MODELO, de compose.yaml.

# Version fija de la imagen base: la misma de Python del entorno virtual local (3.14)
FROM python:3.14-slim

# Sin archivos .pyc y con la salida de Python sin bufer (los registros salen al momento)
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# Primero las dependencias: esta capa se reutiliza mientras requirements.txt no cambie
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Despues el codigo: solo la carpeta servicio/ (los scripts de prueba quedan fuera)
COPY servicio/ servicio/

# Usuario sin privilegios
RUN useradd --create-home --uid 10001 app
USER app

EXPOSE 8000

# Comprobacion de salud: compose.yaml la usa para que la interfaz espere a la API
HEALTHCHECK --interval=5s --timeout=3s --start-period=5s --retries=3 \
  CMD python -c "import urllib.request as u; u.urlopen('http://127.0.0.1:8000/salud')"

CMD ["uvicorn", "servicio.main:app", "--host", "0.0.0.0", "--port", "8000"]
