COMPOSE := docker compose
PROJECT_NAME := zoometf
PYTHON := .venv/bin/python
PYTEST := .venv/bin/pytest

.PHONY: setup up down restart status logs test check test-backend test-frontend build build-frontend health-check clean pull-model

setup:
	python3.12 -m venv .venv
	.venv/bin/pip install -r backend/requirements.txt
	npm ci --prefix frontend

up:
	$(COMPOSE) -p $(PROJECT_NAME) up --build -d

down:
	$(COMPOSE) -p $(PROJECT_NAME) down

restart: down up

status:
	$(COMPOSE) -p $(PROJECT_NAME) ps

logs:
	$(COMPOSE) -p $(PROJECT_NAME) logs -f

logs-backend:
	$(COMPOSE) -p $(PROJECT_NAME) logs -f backend

logs-ollama:
	$(COMPOSE) -p $(PROJECT_NAME) logs -f ollama

test: check test-backend test-frontend build-frontend

check:
	.venv/bin/pip check
	.venv/bin/ruff check backend models api
	.venv/bin/ruff format --check backend models api

test-backend:
	$(PYTEST) -q

test-frontend:
	CI=true npm test --prefix frontend -- --runInBand

build: build-frontend

build-frontend:
	npm run build --prefix frontend

pull-model:
	$(COMPOSE) -p $(PROJECT_NAME) exec ollama ollama pull llama3:8b

health-check:
	curl --fail --silent http://localhost:8000/health
	curl --fail --silent http://localhost:9200/_cluster/health
	curl --fail --silent http://localhost:11434/api/tags

clean:
	$(COMPOSE) -p $(PROJECT_NAME) down --remove-orphans
