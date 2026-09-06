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
# Ship the Alembic config so migrations can run from this image — both the
# documented local step (`docker compose exec api alembic upgrade head`) and the
# forward-only pre-deploy step (docs-v2/13-devops.md §13.5). The DB URL comes from
# DECISIONOS_* env via app.migrations.env; alembic.ini only sets script_location.
COPY alembic.ini ./
USER appuser
EXPOSE 8000
# Health checks are defined PER SERVICE in docker-compose.yml, not baked here:
# this one image runs both the HTTP `api` and the non-HTTP `worker` (a queue
# consumer). A baked HTTP probe would wrongly mark the worker unhealthy.
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
