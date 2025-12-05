FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY src/ ./src/

ENV PORT=8003
ENV PYTHONUNBUFFERED=1
ENV PYTHONPATH=/app/src

EXPOSE 8003

CMD exec gunicorn --bind :$PORT --workers 1 --threads 8 --timeout 0 src.main:app
