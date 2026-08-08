# syntax=docker/dockerfile:1
# One image, two entrypoints (api / worker) — ADR-0001, ADR-0012.
# Multi-stage, slim, non-root; the runtime command is overridden per service in
# docker-compose.yml (uvicorn for api, `python -m app.worker` for worker).

FROM python:3.12-slim AS base
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    PATH="/opt/venv/bin:$PATH"
WORKDIR /app

# ---- builder: resolve dependencies into an isolated venv with uv ----
FROM base AS builder
RUN pip install --no-cache-dir uv
COPY pyproject.toml ./
COPY app ./app
RUN uv venv /opt/venv \
    && uv pip install --python /opt/venv/bin/python .

# ---- runtime: slim, non-root ----
FROM base AS runtime
RUN useradd --create-home --uid 1001 appuser
COPY --from=builder /opt/venv /opt/venv
COPY --from=builder /app/app ./app
USER appuser
EXPOSE 8000
HEALTHCHECK --interval=15s --timeout=5s --start-period=10s --retries=5 \
    CMD python -c "import urllib.request,sys; sys.exit(0 if urllib.request.urlopen('http://localhost:8000/v1/health/live').status==200 else 1)"
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
