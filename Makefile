# DecisionOS — developer task runner (V2 Lean layout).
# Commands operate on the V2 monolith: one `app/` package (api + worker
# entrypoints) at the repo root, and the `apps/web` frontend.
# NOTE: targets assume the Sprint 0 scaffold exists (see docs-v2/sprint-0.md);
# they are the intended interface, formalized by Sprint 0 task C3.

.PHONY: help up down build logs api-shell worker-shell test lint fmt typecheck migrate migrate-down api worker demo web-dev

help: ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-14s\033[0m %s\n", $$1, $$2}'

up: ## Start the full stack with Docker Compose
	docker compose up --build

down: ## Stop and remove containers
	docker compose down

build: ## Build all images
	docker compose build

logs: ## Tail logs
	docker compose logs -f

api-shell: ## Shell into the api container
	docker compose exec api bash

worker-shell: ## Shell into the worker container
	docker compose exec worker bash

test: ## Run backend tests
	pytest

lint: ## Lint backend
	ruff check .

fmt: ## Format backend
	ruff format .

typecheck: ## Type-check backend
	mypy app

migrate: ## Apply database migrations (creates schema, RLS, and the app role)
	alembic upgrade head

migrate-down: ## Roll back the last migration
	alembic downgrade -1

api: ## Run the API locally (uvicorn; requires migrated DB + Redis)
	uvicorn app.main:app --reload --port 8000

worker: ## Run the worker locally (consumes the Redis run queue)
	python -m app.worker

demo: ## Run the deterministic end-to-end demo (fake provider + stub connectors)
	python -m scripts.demo

web-dev: ## Run the web app in dev mode
	cd apps/web && npm run dev
