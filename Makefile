.PHONY: help up down build logs api-shell test lint fmt typecheck web-dev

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

test: ## Run backend tests
	cd services/api && pytest

lint: ## Lint backend
	cd services/api && ruff check .

fmt: ## Format backend
	cd services/api && ruff format .

typecheck: ## Type-check backend
	cd services/api && mypy app

web-dev: ## Run the web app in dev mode
	cd apps/web && npm run dev
