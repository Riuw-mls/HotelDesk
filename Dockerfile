# QonaqHub backend image (multi-stage, non-root)
FROM python:3.12-slim AS base
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1
WORKDIR /app

FROM base AS deps
COPY requirements.txt .
RUN pip install --upgrade pip && pip install -r requirements.txt

FROM base AS runtime
COPY --from=deps /usr/local /usr/local
COPY backend ./backend
COPY migrations ./migrations
COPY seed_data ./seed_data
COPY alembic.ini .
RUN useradd --create-home --uid 10001 qonaq && chown -R qonaq /app
USER qonaq
EXPOSE 8000
HEALTHCHECK --interval=15s --timeout=3s CMD python -c "import urllib.request;urllib.request.urlopen('http://127.0.0.1:8000/api/health')"
CMD ["sh", "-c", "alembic upgrade head && python seed_data/seed.py && uvicorn app.main:app --host 0.0.0.0 --port 8000 --app-dir backend"]
