FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app/src \
    QDRANT_URL=http://qdrant:6333 \
    HF_HOME=/app/.cache/huggingface

WORKDIR /app

COPY requirements-phase2.txt .
RUN pip install --no-cache-dir -r requirements-phase2.txt
RUN python -m spacy download en_core_web_sm

COPY src ./src

RUN useradd --create-home --uid 10001 appuser \
    && mkdir -p /app/.cache/huggingface \
    && chown -R appuser:appuser /app

USER appuser
EXPOSE 8000

HEALTHCHECK --interval=15s --timeout=5s --start-period=30s --retries=5 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/health', timeout=3)"

CMD ["uvicorn", "phase2_api:app", "--host", "0.0.0.0", "--port", "8000"]
