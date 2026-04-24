# External Integrations

**Analysis Date:** 2026-04-20

## APIs & External Services

**Application runtime services:**
- PostgreSQL - Primary persistence for application data and local backing store for Temporal.
  - SDK/Client: `sqlalchemy` + `asyncpg` declared in `pyproject.toml`, wired through `python_backend_template/db/engine.py`, `python_backend_template/common/container.py`, and `alembic/env.py`
  - Auth: `DATABASE__DSN` for the app; `POSTGRES_DB`, `POSTGRES_USER`, and `POSTGRES_PASSWORD` for the local container in `docker-compose.yml`
- Temporal - Workflow orchestration backend used by the application service layer and the worker runtime.
  - SDK/Client: `temporalio` declared in `pyproject.toml`, connected through `temporalio.client.Client.connect` in `python_backend_template/common/container.py`
  - Auth: `TEMPORAL__TARGET` and `TEMPORAL__NAMESPACE` loaded via `python_backend_template/di/configure.py` from defaults in `python_backend_template/common/settings.py`

**Developer tooling services:**
- Temporal UI - Browser UI for local workflow inspection.
  - SDK/Client: Container image `temporalio/ui:latest` in `docker-compose.yml`
  - Auth: `TEMPORAL_ADDRESS` in `docker-compose.yml`
- Alembic - Schema migration runtime for PostgreSQL.
  - SDK/Client: `alembic` declared in the `dev` dependency group in `pyproject.toml`, configured by `alembic.ini` and `alembic/env.py`
  - Auth: Uses `DATABASE__DSN` resolved in `alembic/env.py`
- VS Code SQLTools PostgreSQL connection - Editor-only development integration.
  - SDK/Client: VS Code extensions `mtxr.sqltools` and `mtxr.sqltools-driver-pg` configured in `.devcontainer/devcontainer.json`
  - Auth: Connection profile is defined inline in `.devcontainer/devcontainer.json`

**Configured but not implemented external services:**
- Papertrail - Destination settings exist, but there is no network sink or handler configured.
  - SDK/Client: Not detected beyond config keys in `python_backend_template/common/settings.py`
  - Auth: `PAPERTRAIL__HOST` and `PAPERTRAIL__PORT` can be loaded by `python_backend_template/di/configure.py`

## Data Storage

**Databases:**
- PostgreSQL 16 local container in `docker-compose.yml`
  - Connection: `DATABASE__DSN`
  - Client: Async SQLAlchemy engine and sessions in `python_backend_template/db/engine.py` and `python_backend_template/common/container.py`
- Temporal metadata persistence on PostgreSQL
  - Connection: `POSTGRES_USER`, `POSTGRES_PWD`, and `POSTGRES_SEEDS` in the `temporal` service of `docker-compose.yml`
  - Bootstrap: `docker/initdb/01-create-temporal-db.sql` creates the `temporal` database locally

**File Storage:**
- Local filesystem only. Docker named volumes `postgres_data` and `venv` are defined in `docker-compose.yml`.

**Caching:**
- None detected. No Redis, Memcached, or cache client dependency appears in `pyproject.toml`, and no cache integration code exists under `python_backend_template/`.

## Authentication & Identity

**Auth Provider:**
- Not detected.
  - Implementation: No authentication middleware, JWT library, session backend, OAuth client, or identity provider integration is present in `pyproject.toml` or under `python_backend_template/`.

## Monitoring & Observability

**Error Tracking:**
- None detected. No Sentry, Rollbar, OpenTelemetry exporter, or similar dependency is declared in `pyproject.toml`.

**Logs:**
- Application logging uses `loguru` in `python_backend_template/common/app.py` and `python_backend_template/components/service/foo_service.py`.
- Non-local environments switch Loguru to serialized stderr logging in `python_backend_template/common/app.py`.
- Alembic logging uses the stdlib logging configuration in `alembic.ini` and `alembic/env.py`.
- Papertrail host and port defaults are present in `python_backend_template/common/settings.py`, but there is no outbound Papertrail integration code.

## CI/CD & Deployment

**Hosting:**
- Container deployment is the only packaged target. The runtime image is defined in `Dockerfile`.

**CI Pipeline:**
- None detected. No `.github/workflows/`, `.gitlab-ci.yml`, CircleCI config, Helm chart, Terraform, or Kubernetes manifests are present in the repository.

## Environment Configuration

**Required env vars:**
- None are strictly required for local startup because `python_backend_template/di/configure.py` loads defaults from `python_backend_template/common/settings.py`.
- Runtime overrides supported by the app and worker are `HOST`, `PORT`, `ENVIRONMENT`, `LOG__LEVEL`, `DATABASE__DSN`, `DATABASE__ECHO`, `TEMPORAL__TARGET`, `TEMPORAL__NAMESPACE`, `TEMPORAL__MAX_WORKERS`, `OUTBOX__MAX_ATTEMPTS`, `OUTBOX__POLL_INTERVAL_SECONDS`, `OUTBOX__BATCH_SIZE`, `DISABLED_ENDPOINTS`, `PAPERTRAIL__HOST`, and `PAPERTRAIL__PORT`.
- Local container orchestration also injects `POSTGRES_HOST`, `POSTGRES_PORT`, `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_PWD`, `POSTGRES_SEEDS`, `TEMPORAL_ADDRESS`, and `INSIDE_DEV_CONTAINER` in `docker-compose.yml`.

**Secrets location:**
- Local development credentials are committed inline in `docker-compose.yml` and `.devcontainer/devcontainer.json`.
- Docker builds exclude `.env` and `.env.*` via `.dockerignore`, but no root-level `.env` file is committed in the repository snapshot analyzed here.

## Webhooks & Callbacks

**Incoming:**
- None detected. The HTTP surface in `python_backend_template/api/routes/home.py`, `python_backend_template/api/routes/__init__.py`, `python_backend_template/api/routes/v1/__init__.py`, and `python_backend_template/api/routes/v1/user.py` exposes application routes only; there is no webhook-specific handler.

**Outgoing:**
- Temporal workflow RPC calls are the only active outbound integration. `python_backend_template/components/service/foo_service.py` invokes `temporal.execute_workflow(...)` against the Temporal backend configured in `python_backend_template/common/container.py`.
- No HTTP client integrations were detected. There is no `httpx`, `requests`, or comparable outbound REST client declared in `pyproject.toml` or used under `python_backend_template/`.

---

*Integration audit: 2026-04-20*
