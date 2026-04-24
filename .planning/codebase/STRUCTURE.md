# Codebase Structure

**Analysis Date:** 2026-04-20

## Directory Layout

```text
python-backend-template/
├── .devcontainer/                 # VS Code devcontainer bootstrap and editor extensions
├── .planning/
│   └── codebase/                  # Generated codebase contract docs
├── alembic/                       # Alembic environment and schema revisions
│   └── versions/                  # Migration scripts
├── docker/
│   └── initdb/                    # Database bootstrap SQL for local containers
├── python_backend_template/                     # Application package
│   ├── boot/                      # Executable entrypoints (one sub-package per runnable process)
│   │   ├── api/                   # FastAPI entrypoint, route composition, middleware
│   │   │   ├── middlewares/       # HTTP middleware registration
│   │   │   └── routes/            # Route modules and versioned routers
│   │   │       └── v1/            # Version 1 HTTP endpoints
│   │   ├── outbox/                # Outbox engine entrypoint and message dispatching
│   │   └── workflows/             # Temporal worker app, workflows, activities
│   │       ├── activities/        # Temporal activity definitions
│   │       └── flows/             # Temporal workflow definitions
│   ├── common/                    # Shared app bootstrap, container, settings, utilities
│   ├── components/                # Injectable business modules
│   │   ├── repo/                  # Persistence repositories
│   │   └── service/               # Application services
│   ├── db/                        # SQLAlchemy engine, session context, transaction helpers, models
│   │   └── models/                # ORM model definitions
│   ├── di/                        # DI decorators, autowiring, config binding
│   ├── domain/                    # Pydantic command/result models and enums
│   ├── errors/                    # Shared exception types
├── tests/                         # Pytest suites
│   └── unit/                      # Unit tests for DI, repositories, and services
├── docker-compose.yml             # Local dev shell plus runtime-profiled API, worker, Postgres, and Temporal topology
├── Dockerfile                     # Production image definition
├── Dockerfile.dev                 # Development image definition
├── Makefile                       # Host/container commands
├── pyproject.toml                 # Python package metadata and dependencies
├── README.md                      # Developer quick-start notes
└── uv.lock                        # Locked dependency graph for uv
```

## Directory Purposes

**`python_backend_template/boot/`:**
- Purpose: Group all executable process entrypoints under a single namespace. Every sub-package here is a runnable Python module (`python -m python_backend_template.boot.<name>`).
- Contains: `python_backend_template/boot/api/`, `python_backend_template/boot/outbox/`, `python_backend_template/boot/workflows/`

**`python_backend_template/boot/api/`:**
- Purpose: Own the HTTP runtime and all FastAPI-facing concerns.
- Contains: `python_backend_template/boot/api/__main__.py`, `python_backend_template/boot/api/app.py`, `python_backend_template/boot/api/routes/`, and `python_backend_template/boot/api/middlewares/`
- Key files: `python_backend_template/boot/api/__main__.py`, `python_backend_template/boot/api/app.py`, `python_backend_template/boot/api/routes/__init__.py`, `python_backend_template/boot/api/routes/v1/user.py`, `python_backend_template/boot/api/middlewares/db_session.py`

**`python_backend_template/common/`:**
- Purpose: Hold the shared runtime bootstrap that both the API and the worker use.
- Contains: Shared app factory, DI container, default settings, and utilities.
- Key files: `python_backend_template/common/app.py`, `python_backend_template/common/container.py`, `python_backend_template/common/settings.py`, `python_backend_template/common/utils.py`

**`python_backend_template/components/service/`:**
- Purpose: Hold injectable service-layer orchestration code.
- Contains: `FooService`, `UserService`, and `OutboxService`
- Key files: `python_backend_template/components/service/foo_service.py`, `python_backend_template/components/service/user_service.py`, `python_backend_template/components/service/outbox_service.py`

**`python_backend_template/components/repo/`:**
- Purpose: Hold persistence adapters that translate between domain models and SQLAlchemy models.
- Contains: `UserRepo` and `OutboxRepo`
- Key files: `python_backend_template/components/repo/user_repo.py`, `python_backend_template/components/repo/outbox_repo.py`

**`python_backend_template/db/`:**
- Purpose: Hold infrastructure code for database connectivity and transaction scope.
- Contains: Async engine factory, contextvar session state, transaction decorators, and ORM models.
- Key files: `python_backend_template/db/engine.py`, `python_backend_template/db/context.py`, `python_backend_template/db/transaction.py`, `python_backend_template/db/models/base.py`, `python_backend_template/db/models/user.py`, `python_backend_template/db/models/outbox.py`

**`python_backend_template/di/`:**
- Purpose: Hold the DI conventions that every injectable module relies on.
- Contains: Decorators, autowiring scanner, and env-to-config binding helpers.
- Key files: `python_backend_template/di/decorators.py`, `python_backend_template/di/autowire.py`, `python_backend_template/di/configure.py`

**`python_backend_template/domain/`:**
- Purpose: Define transport-safe domain objects shared across routes, services, and repos.
- Contains: Pydantic models and enums for users and outbox messages.
- Key files: `python_backend_template/domain/user.py`, `python_backend_template/domain/outbox.py`

**`python_backend_template/boot/workflows/`:**
- Purpose: Hold the Temporal worker runtime plus registered workflow/activity modules.
- Contains: Worker entrypoint, worker app factory, flows, and activities.
- Key files: `python_backend_template/boot/workflows/__main__.py`, `python_backend_template/boot/workflows/app.py`, `python_backend_template/boot/workflows/flows/say_hello.py`, `python_backend_template/boot/workflows/activities/say_hello.py`

**`alembic/`:**
- Purpose: Hold migration execution logic and generated schema revisions.
- Contains: `env.py`, `script.py.mako`, and versioned migration files.
- Key files: `alembic/env.py`, `alembic/versions/31244f9326cf_create_users_table.py`

**`docker/`:**
- Purpose: Hold local container bootstrap assets that are mounted into supporting services.
- Contains: SQL initialization scripts for the local Postgres container.
- Key files: `docker/initdb/01-create-temporal-db.sql`

**`tests/`:**
- Purpose: Hold the automated test suite.
- Contains: Unit tests for DI helpers, repositories, and services.
- Key files: `tests/unit/di/test_decorators.py`, `tests/unit/di/test_configure.py`, `tests/unit/components/repo/test_user_repo.py`, `tests/unit/components/repo/test_outbox_repo.py`, `tests/unit/components/service/test_user_service.py`, `tests/unit/components/service/test_outbox_service.py`

## Key File Locations

**Entry Points:**
- `python_backend_template/boot/api/__main__.py`: API process bootstrap and Uvicorn startup.
- `python_backend_template/boot/workflows/__main__.py`: Temporal worker bootstrap.
- `python_backend_template/boot/outbox/__main__.py`: Outbox engine bootstrap.
- `python_backend_template/boot/api/app.py`: API-specific shared app factory wrapper.
- `python_backend_template/boot/workflows/app.py`: Worker-specific shared app factory wrapper.
- `alembic/env.py`: Migration runtime entrypoint.
- `Makefile`: Top-level developer command entrypoint.

**Configuration:**
- `pyproject.toml`: Dependencies and Python package metadata.
- `python_backend_template/common/settings.py`: Default environment-backed application settings.
- `python_backend_template/common/container.py`: Config-backed resource provider definitions.
- `docker-compose.yml`: Local dev-shell service plus `runtime` profile services for the API and Temporal worker.
- `Dockerfile.dev`: Development image and devcontainer base.
- `Dockerfile`: Production image.
- `.devcontainer/devcontainer.json`: Devcontainer bootstrap.

**Core Logic:**
- `python_backend_template/components/service/user_service.py`: User registration orchestration.
- `python_backend_template/components/service/outbox_service.py`: Outbox orchestration and retry scheduling.
- `python_backend_template/components/repo/user_repo.py`: User persistence.
- `python_backend_template/components/repo/outbox_repo.py`: Outbox persistence.
- `python_backend_template/db/models/__init__.py`: Central ORM model exports for Alembic metadata registration.
- `python_backend_template/workflows/flows/say_hello.py`: Registered Temporal workflow.
- `python_backend_template/workflows/activities/say_hello.py`: Registered Temporal activities.

**Testing:**
- `tests/unit/components/repo/`: Repository tests.
- `tests/unit/components/service/`: Service tests.
- `tests/unit/di/`: DI helper tests.

## Naming Conventions

**Files:**
- Python modules use `snake_case.py`, for example `python_backend_template/components/service/user_service.py` and `python_backend_template/api/middlewares/db_session.py`.
- Package markers use `__init__.py` throughout `python_backend_template/`.
- Versioned API modules live under a version directory such as `python_backend_template/api/routes/v1/`.
- Planning docs under `.planning/codebase/` use uppercase Markdown names such as `.planning/codebase/ARCHITECTURE.md` and `.planning/codebase/STRUCTURE.md`.

**Directories:**
- Runtime concerns are split by layer, not by feature: `api`, `common`, `components`, `db`, `di`, `domain`, `workflows`.
- Injectable application code is subdivided by role inside `python_backend_template/components/`, currently `repo/` and `service/`.
- Workflow code is subdivided by Temporal role inside `python_backend_template/workflows/`, currently `flows/` and `activities/`.

## Where to Add New Code

**New HTTP feature:**
- Route handler: add a module under `python_backend_template/api/routes/` or `python_backend_template/api/routes/v1/` if it belongs to the versioned API.
- Router registration: include the router from `python_backend_template/api/routes/__init__.py` or `python_backend_template/api/routes/v1/__init__.py`.
- Request-scoped DB access: rely on `python_backend_template/api/middlewares/db_session.py` and `python_backend_template/db/transaction.py`; do not create sessions directly inside routes.

**New service or business module:**
- Service implementation: add it under `python_backend_template/components/service/`.
- DI registration: decorate it with `@singleton()`, `@factory()`, `@component()`, or `@group()` from `python_backend_template/di/decorators.py`.
- Constructor dependencies: inject dependencies through `dependency_injector.wiring` and `Provide[...]`, following `python_backend_template/components/service/user_service.py`.

**New repository or persistence adapter:**
- Repository implementation: add it under `python_backend_template/components/repo/`.
- ORM model: add it under `python_backend_template/db/models/`.
- Domain model: add the command/result shape under `python_backend_template/domain/` when the repository should return typed domain objects.
- Session access: use `@transaction.inject` from `python_backend_template/db/transaction.py` instead of creating ad hoc sessions.

**New workflow capability:**
- Workflow definition: add it under `python_backend_template/workflows/flows/`.
- Activity definition: add it under `python_backend_template/workflows/activities/`.
- Registration: decorate workflows and activities with `@group("temporal__workflows")` or `@group("temporal__activities")` so `python_backend_template/workflows/__main__.py` discovers them automatically.

**New shared infrastructure helper:**
- Shared bootstrap/config/container code: add it under `python_backend_template/common/`.
- DI-specific scanning or decorator behavior: add it under `python_backend_template/di/`.
- Database infrastructure: add it under `python_backend_template/db/`.

**Tests:**
- Unit tests for services: add them under `tests/unit/components/service/`.
- Unit tests for repositories: add them under `tests/unit/components/repo/`.
- DI tests: add them under `tests/unit/di/`.
- Keep pytest-compatible names such as `test_user_service.py`.

## Special Directories

**`.planning/codebase/`:**
- Purpose: Persist codebase mapping documents used by the GSD workflow.
- Generated: Yes
- Committed: Yes

**`.devcontainer/`:**
- Purpose: Define the VS Code devcontainer workflow and extensions.
- Generated: No
- Committed: Yes

**`alembic/versions/`:**
- Purpose: Store migration revisions.
- Generated: Yes
- Committed: Yes

**`docker/initdb/`:**
- Purpose: Seed supporting databases for the local Docker Compose environment.
- Generated: No
- Committed: Yes

**`.pytest_cache/`:**
- Purpose: Store local pytest cache artifacts.
- Generated: Yes
- Committed: No

**`.venv/`:**
- Purpose: Store the local virtual environment used by `uv`.
- Generated: Yes
- Committed: No

**`.vscode/`:**
- Purpose: Store repository-local editor settings.
- Generated: No
- Committed: Yes

---

*Structure analysis: 2026-04-20*
