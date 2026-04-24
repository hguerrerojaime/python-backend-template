# python-backend-template

Python Backend Template

## Tech Stack

### API

The HTTP layer is built on **FastAPI** served by **Uvicorn** (ASGI). Routes are defined under `python_backend_template/boot/api/routes/` and wired into the application via a shared **Dependency Injector** container. A request-scoped middleware in `python_backend_template/boot/api/middlewares/db_session.py` binds an async SQLAlchemy session to each request. Persistence uses **SQLAlchemy 2 async** with **asyncpg** against **PostgreSQL 16**.

Key endpoints:
- `GET /health` — liveness check
- `GET /foo` — triggers a Temporal workflow via `FooService`
- `POST /v1/user/` — registers a new user

### Temporal

Workflow orchestration is handled by **Temporal** via the `temporalio` Python SDK. The worker process registers workflows and activities discovered through the DI container's grouping decorators (`@group("temporal__workflows")` and `@group("temporal__activities")`). The worker polls the `python_backend_template` task queue.

The `SayHelloWorkflow` serves as a reference workflow — it concurrently executes three activities and returns a composed result. The `UserRegistrationWorkflow` demonstrates a more realistic registration flow with a `SendWelcomeEmailActivity`.

The Temporal backend and its UI run locally as Docker Compose services. The UI is accessible at `http://localhost:9000`.

### Outbox

Reliable event dispatch is implemented using the **Transactional Outbox** pattern. `OutboxService` writes outbox entries to the `outbox` table within the same database transaction as the triggering operation. A separate `outbox` worker process polls that table and dispatches pending entries via `OutboxEngine`, retrying up to `OUTBOX__MAX_ATTEMPTS` times before marking them as failed.

## Dependency Management

This project uses `uv` for dependency resolution, virtual environment management, and command execution.

Common commands:

```bash
uv sync --all-groups
uv run pytest
uv run python -m python_backend_template.boot.api
uv run python -m python_backend_template.boot.workflows
curl http://localhost:8080/health
```

Docker Compose keeps the `app` service as an interactive dev shell and exposes runnable runtime services through the `runtime` profile:

```bash
make setup
make docker-run-api
make docker-run-workflows
make docker-stop-runtime
```

## Runnables

There are three independent processes in this template:

| Process | Description | Entry point |
|---|---|---|
| **API** | FastAPI/Uvicorn HTTP server | `python_backend_template.boot.api` |
| **Temporal worker** | Polls the Temporal task queue and executes workflows and activities | `python_backend_template.boot.workflows` |
| **Outbox worker** | Polls the outbox table and dispatches pending events | `python_backend_template.boot.outbox` |

### Running locally (inside dev container)

```bash
make run-api          # starts the FastAPI server on port 8080
make run-workflows    # starts the Temporal worker
make run-outbox       # starts the Outbox worker
```

Or directly with `uv`:

```bash
uv run python -m python_backend_template.boot.api
uv run python -m python_backend_template.boot.workflows
uv run python -m python_backend_template.boot.outbox
```

### Running with Docker Compose (from host)

```bash
make docker-run-api
make docker-run-workflows
make docker-run-outbox
make docker-stop-runtime   # stops all runtime services
```

All three processes share the same DI container bootstrap and configuration. Run them in separate terminals or containers as needed.

## Database Migrations (Alembic)

Alembic is configured in this repository with async SQLAlchemy support.

Common commands:

```bash
# inside dev container
make db-revision MESSAGE="create users table"
make db-upgrade
make db-downgrade

# from host
make docker-db-revision MESSAGE="create users table"
make docker-db-upgrade
make docker-db-downgrade
```
