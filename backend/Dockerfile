FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends libgomp1 && rm -rf /var/lib/apt/lists/*

COPY backend/requirements.txt /app/requirements.txt

RUN pip install --no-cache-dir -r requirements.txt

RUN groupadd --gid 10001 agentguard \
    && useradd --uid 10001 --gid 10001 \
       --create-home agentguard

COPY backend /app/backend
COPY evaluation /app/evaluation
COPY pytest.ini /app/pytest.ini

RUN python -m evaluation.training.train_xgboost

RUN mkdir -p /app/data \
    && chown -R agentguard:agentguard /app

USER agentguard

EXPOSE 8000

CMD ["sh", "-c", "python -c 'from backend.app.db.database import init_db; init_db()' && exec uvicorn backend.app.main:app --host 0.0.0.0 --port 8000"]
