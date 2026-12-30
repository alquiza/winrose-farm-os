FROM python:3.12-slim

WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

COPY modules/env-monitoring/anomaly_scorer.py /app/anomaly_scorer.py

CMD ["python", "-c", "import anomaly_scorer; print('env-ingest scorer ready')"]
