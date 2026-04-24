# Architecture

**Analysis Date:** 2026-04-20

## Pattern Overview

**Overall:** Dependency-injected modular backend with two runtime entrypoints: a FastAPI HTTP process and a Temporal worker process.

**Key Characteristics:**
- Both runtimes share the same container bootstrap in `python_backend_template/common/app.py` and the same declarative resource container in `python_backend_template/common/container.py`.
- Injectable application code is discovered by scanning decorated classes and functions under package boundaries such as `python_backend_template/components/` and `python_backend_template/workflows/`.
- Persistence is layered as request/workflow-facing services in `python_backend_template/components/service/`, repositories in `python_backend_template/components/repo/`, SQLAlchemy models in `python_backend_template/db/models/`, and Pydantic domain models in `python_backend_template/domain/`.

## Layers

**Runtime Entry Points:**
- Purpose: Start long-running processes and assemble framework-specific runtime objects.
- Location: `python_backend_template/boot/api/__main__.py`, `python_backend_template/boot/workflows/__main__.py`
- Contains: Uvicorn startup for the API and Temporal worker startup for workflow execution.
- Depends on: `python_backend_template/boot/api/app.py`, `python_backend_template/boot/workflows/app.py`, `python_backend_template/boot/api/routes/`, `python_backend_template/boot/api/middlewares/`, `temporalio.worker.Worker`
- Used by: `make run-api`, `make run-workflows`, `make docker-run-api`, `make docker-run-workflows`, `uv run python -m python_backend_template.boot.api`, `uv run python -m python_backend_template.boot.workflows`

**Shared Bootstrap and Container:**
- Purpose: Build the DI container, load config, configure logging, initialize resources, and shut them down cleanly.
- Location: `python_backend_template/common/app.py`, `python_backend_template/common/container.py`, `python_backend_template/common/settings.py`, `python_backend_template/common/__init__.py`
- Contains: `create_app()` context manager, `Container`, default settings, and shared exports.
- Depends on: `python_backend_template/di/autowire.py`, `python_backend_template/di/configure.py`, `python_backend_template/db/engine.py`, `temporalio.client.Client`
- Used by: `python_backend_template/api/app.py`, `python_backend_template/workflows/app.py`, `alembic/env.py`

**HTTP Interface Layer:**
- Purpose: Define HTTP routes, request middleware, and API composition.
- Location: `python_backend_template/api/routes/`, `python_backend_template/api/middlewares/`, `python_backend_template/api/app.py`, `python_backend_template/api/__main__.py`
- Contains: Route modules such as `python_backend_template/api/routes/home.py` and `python_backend_template/api/routes/v1/user.py`, plus request-scoped DB session middleware in `python_backend_template/api/middlewares/db_session.py`.
- Depends on: FastAPI, DI wiring from `dependency_injector.wiring`, services from `python_backend_template/components/service/`, transaction helpers from `python_backend_template/db/transaction.py`
- Used by: External HTTP clients calling `/health`, `/foo`, and `/v1/user/`

**Application Services:**
- Purpose: Hold business-facing orchestration and integration calls.
- Location: `python_backend_template/components/service/`
- Contains: `FooService`, `UserService`, and `OutboxService`
- Depends on: Repositories in `python_backend_template/components/repo/`, Temporal client resource from `python_backend_template/common/container.py`, config providers, and domain commands from `python_backend_template/domain/`
- Used by: FastAPI routes and any wired modules under `python_backend_template.components` or `python_backend_template.workflows`

**Repository Layer:**
- Purpose: Encapsulate database writes and reads against SQLAlchemy models using the current async session.
- Location: `python_backend_template/components/repo/`
- Contains: `UserRepo` in `python_backend_template/components/repo/user_repo.py` and `OutboxRepo` in `python_backend_template/components/repo/outbox_repo.py`
- Depends on: `python_backend_template/db/transaction.py`, `python_backend_template/db/context.py`, and model classes in `python_backend_template/db/models/`
- Used by: `UserService` and `OutboxService`

**Domain and Persistence Models:**
- Purpose: Separate transport/domain data shapes from ORM persistence models.
- Location: `python_backend_template/domain/`, `python_backend_template/db/models/`
- Contains: Pydantic command/result models in `python_backend_template/domain/user.py` and `python_backend_template/domain/outbox.py`, plus SQLAlchemy models in `python_backend_template/db/models/user.py` and `python_backend_template/db/models/outbox.py`
- Depends on: Pydantic, SQLAlchemy, `uuid_extensions.uuid7`
- Used by: Routes, services, repositories, and Alembic metadata in `alembic/env.py`

**Workflow Execution Layer:**
- Purpose: Register Temporal workflows and activities and expose them to the worker runtime.
- Location: `python_backend_template/workflows/flows/`, `python_backend_template/workflows/activities/`, `python_backend_template/workflows/app.py`, `python_backend_template/workflows/__main__.py`
- Contains: Grouped workflow/activity definitions such as `SayHelloWorkflow` in `python_backend_template/workflows/flows/say_hello.py` and activities in `python_backend_template/workflows/activities/say_hello.py`
- Depends on: Temporal SDK decorators, DI grouping decorators from `python_backend_template/di/decorators.py`, shared container bootstrap
- Used by: `FooService.say_hello()` via the Temporal server and by the worker process in `python_backend_template/workflows/__main__.py`

**Migration Layer:**
- Purpose: Run Alembic migrations using the same runtime configuration as the application.
- Location: `alembic/env.py`, `alembic/versions/31244f9326cf_create_users_table.py`, `alembic.ini`
- Contains: Offline and online migration entrypoints plus revision scripts.
- Depends on: `python_backend_template/common/app.py`, `python_backend_template/common/settings.py`, model exports in `python_backend_template/db/models/__init__.py`, and SQLAlchemy metadata from `python_backend_template/db/models/base.py`
- Used by: `make db-revision`, `make db-upgrade`, `make db-downgrade`

## Data Flow

**API Request Flow (`POST /v1/user/`):**

1. `python_backend_template/api/__main__.py` enters `python_backend_template/api/app.py:create_app()` to initialize the shared `Container`, autowire route and component modules, and initialize resources such as the async DB engine and Temporal client.
2. `python_backend_template/api/middlewares/db_session.py` creates an `AsyncSession` per HTTP request and stores it in the context variable managed by `python_backend_template/db/context.py`.
3. `python_backend_template/api/routes/v1/user.py:create_user()` receives a `RegisterUserCmd`, resolves `UserService` from `Provide["aw.user_service"]`, and executes inside `@transaction.wrap()`.
4. `python_backend_template/components/service/user_service.py:register_user()` delegates persistence to `UserRepo.create_user()`.
5. `python_backend_template/components/repo/user_repo.py:create_user()` retrieves the active session through `@transaction.inject`, writes `UserModel`, flushes it, and maps the ORM object into the domain `User`.
6. FastAPI serializes the returned `User` Pydantic model as the HTTP response.

**HTTP to Temporal Flow (`GET /foo`):**

1. `python_backend_template/api/routes/home.py:foo()` resolves `FooService` from the autowired container.
2. `python_backend_template/components/service/foo_service.py:say_hello()` resolves the `temporal` resource from `Container.temporal`.
3. `FooService` calls `temporal.execute_workflow("SayHelloWorkflow", "Humberto", ...)`.
4. The Temporal server routes that execution to the worker started by `python_backend_template/workflows/__main__.py`.
5. `python_backend_template/workflows/flows/say_hello.py:SayHelloWorkflow.run()` concurrently invokes three registered activities from `python_backend_template/workflows/activities/say_hello.py`.
6. The workflow returns a composed greeting string back through Temporal to `FooService`, and the route returns `{"message": ...}`.

**Worker Boot Flow:**

1. `python_backend_template/workflows/__main__.py` enters `python_backend_template/workflows/app.py:create_app()`.
2. That app factory scans `python_backend_template.components`, `python_backend_template.workflows.flows`, and `python_backend_template.workflows.activities`.
3. `python_backend_template/di/autowire.py` collects grouped providers declared with `@group("temporal__workflows")` and `@group("temporal__activities")`.
4. The worker pulls grouped lists from `app.aw.temporal__workflows()` and `app.aw.temporal__activities()`.
5. `temporalio.worker.Worker` starts polling the `python_backend_template` task queue using the shared Temporal client resource.

**Migration Flow:**

1. `alembic/env.py` normalizes `DATABASE__DSN` to the asyncpg driver when needed.
2. `alembic/env.py` imports `python_backend_template.db.models` so every exported ORM model is registered with `BaseModel.metadata` before autogeneration runs.
3. Online migrations call `python_backend_template/common/app.py:create_app()` with empty scan and wiring sets to avoid loading application components.
4. The migration environment resolves `container.db_engine()` and connects through SQLAlchemy.
5. Alembic runs migration scripts against metadata rooted at `python_backend_template/db/models/base.py:BaseModel.metadata`.

**State Management:**
- Runtime configuration is stored in `Container.config` in `python_backend_template/common/container.py` and populated from environment variables by `python_backend_template/di/configure.py`.
- Per-request transaction state is held in the context variable `_session` in `python_backend_template/db/context.py`.
- Long-lived infrastructure resources such as the Temporal client and DB engine are container-managed resources initialized in `python_backend_template/common/app.py`.

## Key Abstractions

**`Container`:**
- Purpose: Explicit home for shared runtime resources and config-backed providers.
- Examples: `python_backend_template/common/container.py`, consumption in `python_backend_template/components/service/foo_service.py` and `python_backend_template/api/__main__.py`
- Pattern: `dependency_injector.containers.DeclarativeContainer` with `providers.Configuration` and `providers.Resource`

**Autowired dynamic container (`aw`):**
- Purpose: Hold scanned component providers and grouped workflow/activity providers.
- Examples: creation in `python_backend_template/di/autowire.py`, consumption in `Provide["aw.user_service"]` in `python_backend_template/api/routes/v1/user.py`
- Pattern: `dependency_injector.containers.DynamicContainer` attached to the root container under the `aw` attribute

**Transaction boundary helpers:**
- Purpose: Reuse the active request session and optionally open a DB transaction.
- Examples: `python_backend_template/db/transaction.py`, route usage in `python_backend_template/api/routes/v1/user.py`, repository usage in `python_backend_template/components/repo/user_repo.py`
- Pattern: Context-variable-backed transaction decorator pair: `wrap()` for scope and `inject` for session injection

**Domain command/result models:**
- Purpose: Define typed inputs and outputs independent of ORM classes.
- Examples: `RegisterUserCmd` and `User` in `python_backend_template/domain/user.py`, outbox models in `python_backend_template/domain/outbox.py`
- Pattern: Pydantic models used at route and service boundaries

**Workflow/activity groups:**
- Purpose: Collect Temporal definitions without hard-coded registration lists.
- Examples: `@group("temporal__workflows")` in `python_backend_template/workflows/flows/say_hello.py`, `@group("temporal__activities")` in `python_backend_template/workflows/activities/say_hello.py`
- Pattern: DI decorator metadata accumulated into list providers by `Autowire._component_scan()`

## Entry Points

**API process:**
- Location: `python_backend_template/boot/api/__main__.py`
- Triggers: `make run-api`, `docker compose exec app make run-api`, `uv run python -m python_backend_template.boot.api`
- Responsibilities: Build FastAPI, register DB session middleware, attach the DI container to `app.state`, include routers, and start Uvicorn

**Workflow worker process:**
- Location: `python_backend_template/boot/workflows/__main__.py`
- Triggers: `make run-workflows`, `uv run python -m python_backend_template.boot.workflows`
- Responsibilities: Build the shared container, resolve grouped workflows/activities, connect to Temporal, and run the worker on task queue `python_backend_template`

**Shared API app factory:**
- Location: `python_backend_template/boot/api/app.py`
- Triggers: Called by `python_backend_template/boot/api/__main__.py`
- Responsibilities: Delegate to the shared common app factory with API-specific scan and wiring modules

**Shared worker app factory:**
- Location: `python_backend_template/workflows/app.py`
- Triggers: Called by `python_backend_template/workflows/__main__.py`
- Responsibilities: Delegate to the shared common app factory with workflow-specific scan and wiring modules

**Migration environment:**
- Location: `alembic/env.py`
- Triggers: `uv run alembic ...` via `make db-*` targets
- Responsibilities: Configure Alembic against application metadata and runtime DB settings

## Error Handling

**Strategy:** Let framework and runtime exceptions bubble unless a local boundary must validate preconditions for DI or transaction state.

**Patterns:**
- `python_backend_template/di/autowire.py` raises `ValueError` if the given container is not a `dependency_injector` container.
- `python_backend_template/db/transaction.py` raises `RuntimeError` when code tries to use the DB session outside an active request or explicit transaction scope.
- Repository methods such as `OutboxRepo.update_status()` and `OutboxRepo.schedule_retry()` in `python_backend_template/components/repo/outbox_repo.py` raise `ValueError` when the target message does not exist.
- No FastAPI exception handlers or domain-specific HTTP translation layer are registered in `python_backend_template/api/__main__.py` or `python_backend_template/api/routes/`.

## Cross-Cutting Concerns

**Logging:** `python_backend_template/common/app.py` configures `loguru` for non-local environments, while `python_backend_template/di/autowire.py` still uses the standard `logging` module and `python_backend_template/components/service/foo_service.py` logs workflow results with `loguru`.

**Validation:** Request payload validation and response serialization rely on Pydantic models in `python_backend_template/domain/` and FastAPI route signatures in `python_backend_template/api/routes/v1/user.py`.

**Authentication:** Not implemented. No auth middleware, security dependencies, or identity providers are wired into `python_backend_template/api/`.

**Database integration:** The async engine is created in `python_backend_template/db/engine.py`, sessions are produced by `Container.db_session_factory` in `python_backend_template/common/container.py`, request scope is attached in `python_backend_template/api/middlewares/db_session.py`, and repositories access the session through `python_backend_template/db/transaction.py`.

**Workflow integration:** Temporal connectivity is a root container resource in `python_backend_template/common/container.py`; workflow/activity registration is DI-driven from `python_backend_template/workflows/`; API code reaches workflows indirectly through `FooService`.

---

*Architecture analysis: 2026-04-20*
