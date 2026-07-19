# ZoomETF

ZoomETF is a French-language ETF exploration application. It combines a React/MUI frontend, a FastAPI API, PostgreSQL, Redis, Elasticsearch, Prometheus/Grafana, and Ollama. The repository also contains an experimental PyTorch/PyTorch Geometric ETF scoring subsystem.

## Current capabilities

- ETF browsing, filtering, identity views, and semantic search.
- Email-code registration and password login with JWT access tokens.
- Redis-backed verification codes and login throttling.
- Protected portfolio routes in both the API and frontend.
- Alpha Vantage, Yahoo Finance, and JustETF integration points.
- A deterministic ETF feature-scoring API plus experimental neural/GNN research models.
- PostgreSQL models and Alembic migrations for users and ETF price history.
- Prometheus metrics and a Grafana/Prometheus container stack.

## Architecture

- `frontend/` — React 19, Material UI, and Nginx production image.
- `backend/app/API/` — composed FastAPI routers for health, authentication, ETF data, semantic search, and scoring.
- `backend/app/db/` and `backend/app/models/` — one canonical SQLAlchemy metadata and migration stack.
- `backend/app/algo/` — experimental 25-feature scoring and graph-model subsystem.
- `monitoring/` — Prometheus scrape configuration.
- `docker-compose.yml` — local multi-service orchestration.

See [Architecture](docs/ARCHITECTURE.md), [API](docs/API.md), and [Technical Decisions](docs/DECISIONS.md).

## Configuration

Never commit runtime secrets. Create local configuration from the templates:

```sh
cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env
```

Replace every placeholder in `backend/.env`, especially `SECRET_KEY`, database credentials, SMTP credentials, and provider API keys. Production secrets should come from the deployment platform's secret store.

## Local development

Python 3.12 and Node 20 are the supported development runtimes.

```sh
make setup
make test
```

Run the full service stack with Docker:

```sh
make up
make health-check
```

The frontend is available on port 80, the backend on port 8000, Grafana on port 3000, Prometheus on port 9090, and pgAdmin on port 5050.

## Validation

```sh
.venv/bin/pytest -q
CI=true npm test --prefix frontend -- --runInBand
npm run build --prefix frontend
```

GitHub Actions and Azure Pipelines run the same backend tests, frontend tests, and production build.

## Security note

Credentials previously committed to this repository must be revoked at their providers even after they are removed from the files and Git history. Repository cleanup cannot revoke an SMTP password, API key, or authorized SSH key on an external service.
