# Technology Stack

**Analysis Date:** 2026-04-20

## Languages

**Primary:**
- Python 3.13 - Application, workflow, database, and migration code live under `python_backend_template/`, `alembic/`, and `tests/`; the runtime contract is declared in `pyproject.toml`, `Dockerfile`, and `Dockerfile.dev`.

**Secondary:**
- TOML - Package metadata and dependency declarations are defined in `pyproject.toml`.
- YAML - Local service orchestration is defined in `docker-compose.yml`.
- SQL - Database bootstrap lives in `docker/initdb/01-create-temporal-db.sql`.
- INI - Alembic runtime and logging config live in `alembic.ini`.
- JSONC - Dev container configuration lives in `.devcontainer/devcontainer.json`.
- Make - Developer entrypoints live in `Makefile`.
- Dockerfile syntax - Development and production images live in `Dockerfile.dev` and `Dockerfile`.

## Runtime

**Environment:**
- Python 3.13 on `python:3.13-slim` is the only application runtime in `Dockerfile` and `Dockerfile.dev`.
- The HTTP runtime is a Uvicorn-served FastAPI app started from `python_backend_template/api/__main__.py`.
- The workflow runtime is a Temporal worker started from `python_backend_template/workflows/__main__.py`.
- PostgreSQL 16 runs as the repository’s local database service in `docker-compose.yml`.
- Temporal auto-setup and Temporal UI run as companion infrastructure in `docker-compose.yml`.

**Package Manager:**
- `uv` is the dependency manager and command runner referenced by `README.md`, `Makefile`, `.devcontainer/devcontainer.json`, `Dockerfile`, and `Dockerfile.dev`.
- Lockfile: `uv.lock` is present in the repository root.
- Manifest: `pyproject.toml` is present in the repository root.

## Frameworks

**Core:**
- FastAPI `>=0.116.1,<1.0.0` - HTTP API framework used by `python_backend_template/api/__main__.py`, `python_backend_template/api/routes/home.py`, and `python_backend_template/api/routes/v1/user.py`.
- Uvicorn `>=0.35.0,<1.0.0` - ASGI server used by `python_backend_template/api/__main__.py`.
- Dependency Injector `>=4.49.0,<5.0.0` - Dependency injection container and resource lifecycle used by `python_backend_template/common/container.py`, `python_backend_template/common/app.py`, and `python_backend_template/di/configure.py`.
- SQLAlchemy `>=2.0.49` - Async ORM and engine layer used by `python_backend_template/db/engine.py`, `python_backend_template/db/models/*.py`, and `python_backend_template/components/repo/*.py`.
- Temporal Python SDK `>=1.25.0` - Workflow client and worker runtime used by `python_backend_template/common/container.py`, `python_backend_template/workflows/__main__.py`, `python_backend_template/workflows/flows/say_hello.py`, and `python_backend_template/workflows/activities/say_hello.py`.

**Testing:**
- Pytest `>=9.0.3,<10.0.0` - Test runner declared in the `dev` dependency group in `pyproject.toml` and executed through `make test` in `Makefile`.

**Build/Dev:**
- Hatchling - Build backend declared in `pyproject.toml`.
- Alembic `>=1.18.4` - Database migration tooling configured by `alembic.ini` and `alembic/env.py`.
- Docker Compose - Local app, PostgreSQL, Temporal, and Temporal UI orchestration in `docker-compose.yml`.
- VS Code Dev Containers - Containerized development workflow in `.devcontainer/devcontainer.json`.
- GNU Make - Host and in-container workflows in `Makefile`.

## Key Dependencies

**Critical:**
- `fastapi` - Defines API routing and request handling in `python_backend_template/api/routes/home.py` and `python_backend_template/api/routes/v1/user.py`.
- `uvicorn[standard]` - Serves the API in `python_backend_template/api/__main__.py`.
- `dependency-injector` - Manages configuration, Temporal client resources, and database resources in `python_backend_template/common/container.py`.
- `sqlalchemy` - Provides the async engine, session management, and ORM models in `python_backend_template/db/engine.py` and `python_backend_template/db/models/*.py`.
- `asyncpg` - PostgreSQL driver used through the `postgresql+asyncpg` DSN configured in `python_backend_template/common/settings.py` and `docker-compose.yml`.
- `temporalio` - Drives workflow execution from `python_backend_template/components/service/foo_service.py` and `python_backend_template/workflows/__main__.py`.

**Infrastructure:**
- `loguru` - Application logging is configured in `python_backend_template/common/app.py` and used in `python_backend_template/components/service/foo_service.py`.
- `uuid7` - UUID generation for persisted models is used in `python_backend_template/db/models/user.py` and `python_backend_template/db/models/outbox.py`.
- `python:3.13-slim` - Base image for development and production in `Dockerfile` and `Dockerfile.dev`.
- `ghcr.io/astral-sh/uv:0.8.13` - Supplies the `uv` and `uvx` binaries copied into both Docker images in `Dockerfile` and `Dockerfile.dev`.
- `postgres:16-alpine` - Local database image in `docker-compose.yml`.
- `temporalio/auto-setup:latest` and `temporalio/ui:latest` - Local Temporal backend and UI images in `docker-compose.yml`.

## Configuration

**Environment:**
- Application defaults are declared in `python_backend_template/common/settings.py`.
- Environment variable loading is centralized in `python_backend_template/di/configure.py`, which maps every settings key to its uppercase env var name, preserving double underscores. Use env vars such as `HOST`, `PORT`, `ENVIRONMENT`, `LOG__LEVEL`, `DATABASE__DSN`, `DATABASE__ECHO`, `TEMPORAL__TARGET`, `TEMPORAL__NAMESPACE`, `TEMPORAL__MAX_WORKERS`, `OUTBOX__MAX_ATTEMPTS`, `OUTBOX__POLL_INTERVAL_SECONDS`, `OUTBOX__BATCH_SIZE`, `DISABLED_ENDPOINTS`, `PAPERTRAIL__HOST`, and `PAPERTRAIL__PORT`.
- Container resource wiring consumes those values in `python_backend_template/common/container.py`, `python_backend_template/api/__main__.py`, and `python_backend_template/workflows/__main__.py`.
- Local development injects `DATABASE__DSN`, `POSTGRES_HOST`, `POSTGRES_PORT`, `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, and `INSIDE_DEV_CONTAINER` in `docker-compose.yml`.
- Docker build context excludes `.env` and `.env.*` in `.dockerignore`; no root-level `.env` file is committed.

**Build:**
- Packaging and dependency metadata: `pyproject.toml`.
- Dependency lockfile: `uv.lock`.
- Migration runtime config: `alembic.ini`.
- Migration environment bootstrap: `alembic/env.py`.
- Development image: `Dockerfile.dev`.
- Production image: `Dockerfile`.
- Local orchestration: `docker-compose.yml`.
- Developer task entrypoints: `Makefile`.
- Dev container bootstrap: `.devcontainer/devcontainer.json`.

## Platform Requirements

**Development:**
- Docker Engine with Docker Compose support is required for `make setup`, `make docker-shell`, `make docker-test`, `make docker-db-upgrade`, and related host workflows in `Makefile`.
- VS Code Dev Containers is supported through `.devcontainer/devcontainer.json`; `postCreateCommand` runs `uv sync --frozen --all-groups`.
- The API is exposed on port `8080`, PostgreSQL on host port `5555`, Temporal gRPC on port `7233`, and Temporal UI on host port `9000` by `docker-compose.yml`.
- Inside the dev container, the supported entrypoints are `make test`, `make run-api`, `make run-workflows`, and Alembic targets in `Makefile`.

**Production:**
- The repository ships a multi-stage container build in `Dockerfile`.
- The production image includes app code and the managed virtualenv, but its `CMD ["python", "-m", "your_app_module"]` placeholder in `Dockerfile` is not aligned with the real entrypoints in `python_backend_template/api/__main__.py` or `python_backend_template/workflows/__main__.py`.

---

*Stack analysis: 2026-04-20*
