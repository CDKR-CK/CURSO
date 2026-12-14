# DOCKER: imagen de la interfaz web (chat en modo oscuro) de la CHOCOLATERIA CK.
# No recibe la clave de Gemini (D-05).
# Se construye solo con lo que hay en la carpeta interfaz/ (build: ./interfaz),
# por eso tiene su propio requirements.txt y su propio .dockerignore.

FROM python:3.14-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY main.py interfaz/main.py

RUN useradd --create-home --uid 10001 app
USER app

EXPOSE 8000

HEALTHCHECK --interval=5s --timeout=3s --start-period=5s --retries=3 \
  CMD python -c "import urllib.request as u; u.urlopen('http://127.0.0.1:8000/salud')"

CMD ["uvicorn", "interfaz.main:app", "--host", "0.0.0.0", "--port", "8000"]
