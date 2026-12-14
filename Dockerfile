FROM python:3.12-slim

WORKDIR /app
ENV PYTHONUNBUFFERED=1

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY main.py ./
COPY utechie ./utechie

# Las preferencias de usuario viven en SQLite: montar un volumen en /app/data para conservarlas
VOLUME /app/data

CMD ["python", "main.py"]
