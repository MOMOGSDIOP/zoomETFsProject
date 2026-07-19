# ZoomETF API

Interactive OpenAPI documentation is exposed at `/docs` by FastAPI.

## Health and monitoring

- `GET /health` — liveness status.
- `GET /ready` — readiness status.
- `GET /metrics` — Prometheus metrics.

## Authentication

- `POST /auth/request-code` with `{ "email": "..." }`.
- `POST /auth/verify-code` with email and a six-digit code. Returns a short-lived `verificationToken`.
- `POST /auth/set-password` with email, a policy-compliant password, and `verificationToken`. Returns an access token.
- `POST /auth/login` with email and password. Returns an access token.
- `GET /auth/me` with `Authorization: Bearer <token>`.

Password setup tokens are scoped to one email and cannot be used as access tokens. Verification codes expire after five minutes. Failed login attempts are limited through Redis.

## ETF and search

- `GET /etf/{ticker}/full` — enriched ETF data.
- `GET /etfs/full` — enriched data for configured ETF symbols.
- `POST /semantic/search` with `{ "query": "..." }` — Ollama criteria extraction and Elasticsearch search.
- `POST /scoring/analyze` with `{ "etfs": [...] }` — deterministic baseline ratings over the canonical feature contract.
