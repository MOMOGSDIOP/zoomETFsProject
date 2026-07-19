# ZoomETF Architecture

```mermaid
flowchart LR
    Browser[React browser client] -->|/api| Nginx[Nginx frontend]
    Nginx --> API[FastAPI backend]
    Nginx --> Ollama[Ollama]
    API --> PostgreSQL[(PostgreSQL)]
    API --> Redis[(Redis)]
    API --> Elasticsearch[(Elasticsearch)]
    API --> Providers[ETF data providers]
    Prometheus[Prometheus] -->|/metrics| API
    Grafana[Grafana] --> Prometheus
    API --> Scoring[Feature scoring and experimental ML]
```

## Request flow

Nginx serves the static React build and forwards `/api/` to FastAPI. The proxy removes the `/api` prefix, so frontend requests such as `/api/auth/login` reach the backend route `/auth/login`.

Authentication verification codes and failed-login counters are stored in Redis so state is shared across backend instances. Users and ETF price history use the canonical SQLAlchemy/PostgreSQL stack. Provider results are cached in Redis.

The scoring API uses a stable 25-feature baseline. Neural and graph models remain an experimental research layer and use a separate 20-feature graph contract.
