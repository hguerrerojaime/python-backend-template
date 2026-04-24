# Codebase Concerns

**Analysis Date:** 2026-04-20

## Tech Debt

## Known Bugs

**Production image cannot start the application as built:**
- Symptoms: `Dockerfile` still ships `CMD ["python", "-m", "your_app_module"]`, which does not exist in this repository.
- Files: `Dockerfile`, `python_backend_template/boot/api/__main__.py`, `python_backend_template/boot/workflows/__main__.py`
- Trigger: Build and run the production image without overriding the command.
- Workaround: Override the container command manually to `python -m python_backend_template.boot.api` or `python -m python_backend_template.boot.workflows`, depending on the intended process.

**Outbox retry scheduling is ineffective:**
- Symptoms: `schedule_retry()` updates `expected_process_at`, but `poll_messages()` selects every pending record without filtering on `expected_process_at` or `max_attempts`.
- Files: `python_backend_template/components/service/outbox_service.py`, `python_backend_template/components/repo/outbox_repo.py`, `python_backend_template/domain/outbox.py`
- Trigger: Call `OutboxService.schedule_retry()` and then poll the outbox again before the scheduled retry time.
- Workaround: None in code. The only safe workaround is to avoid relying on delayed retries until the polling query enforces retry timing and attempt limits.

**Outbox schema is absent from the migration baseline:**
- Symptoms: The repository defines `OutboxModel`, but the only committed migration still creates just the `user` table.
- Files: `python_backend_template/db/models/outbox.py`, `python_backend_template/db/models/__init__.py`, `alembic/env.py`, `alembic/versions/31244f9326cf_create_users_table.py`
- Trigger: Apply migrations to a fresh database and attempt to persist or poll outbox messages.
- Workaround: Add and run a migration that includes `OutboxModel` before using outbox features. Autogeneration now imports the full `python_backend_template.db.models` package, but the baseline revision has not been regenerated.

## Security Considerations

**Local database credentials are committed in multiple developer-facing files:**
- Risk: The same database username, password, and DSN are embedded directly in source-controlled config, which normalizes credential-in-repo patterns and makes rotation harder.
- Files: `docker-compose.yml`, `Makefile`, `.devcontainer/devcontainer.json`, `python_backend_template/common/settings.py`
- Current mitigation: The values are local-development credentials only, not production secrets.
- Recommendations: Move the contract to `.env.example`, load actual values from environment variables, and stop duplicating the same credential set across Compose, editor settings, and Python defaults.

## Performance Bottlenecks

**Application startup eagerly initializes external resources:**
- Problem: `create_app()` initializes all `Container` resources up front, including the Temporal client and database engine, before the API starts serving traffic.
- Files: `python_backend_template/common/app.py`, `python_backend_template/common/container.py`, `python_backend_template/api/__main__.py`
- Cause: `await container.init_resources()` runs during app bootstrap, and `Container` declares Temporal and database resources as always-on infrastructure.
- Improvement path: Split API-only and worker-only resources, or lazily initialize the Temporal client so API startup does not depend on every downstream service being reachable.

**Boot time depends on recursive import scanning:**
- Problem: `Autowire._component_scan()` and `_scan_wiring_modules()` recursively walk packages, import modules, and inspect members before the service is ready.
- Files: `python_backend_template/di/autowire.py`, `python_backend_template/common/app.py`, `python_backend_template/workflows/app.py`
- Cause: Components and grouped workflow/activity registrations are discovered dynamically rather than declared explicitly.
- Improvement path: Replace recursive scanning with explicit registration for stable modules, or at least narrow the scanned packages and cover them with boot tests.

## Fragile Areas

**Request-scoped database access depends on ContextVar state:**
- Files: `python_backend_template/api/middlewares/db_session.py`, `python_backend_template/db/context.py`, `python_backend_template/db/transaction.py`, `python_backend_template/api/routes/v1/user.py`
- Why fragile: Repository methods rely on `transaction.inject` to pull an `AsyncSession` from a `ContextVar`. Any call path outside the HTTP middleware or an explicitly provided session fails with `RuntimeError("No active database session found in context.")`.
- Safe modification: When adding new async entrypoints such as workers, scheduled jobs, or CLI tasks, pass sessions explicitly or create a dedicated transactional boundary instead of assuming the request middleware exists.
- Test coverage: No tests exercise the middleware-to-repository path or the `@transaction.wrap()` route decorator under a real FastAPI request.

**Outbox flow is partially modeled but not fully enforced:**
- Files: `python_backend_template/components/repo/outbox_repo.py`, `python_backend_template/components/service/outbox_service.py`, `python_backend_template/domain/outbox.py`
- Why fragile: The repository tracks `attempt_number`, `max_attempts`, `expected_process_at`, and statuses, but only a subset of those fields drives behavior. It is easy to assume the outbox is production-ready when the scheduling semantics are incomplete.
- Safe modification: Treat the outbox code as a draft subsystem until a poller/dispatcher exists, retry timing is enforced, and the schema is migrated.
- Test coverage: Unit tests cover repository and service method calls, but there are no integration tests validating the full outbox lifecycle against PostgreSQL.

**Workflow registration depends on decorator side effects and group names:**
- Files: `python_backend_template/workflows/app.py`, `python_backend_template/workflows/flows/say_hello.py`, `python_backend_template/workflows/activities/say_hello.py`, `python_backend_template/di/decorators.py`
- Why fragile: Workflow and activity discovery is driven by `@group("temporal__workflows")` and `@group("temporal__activities")`, then resolved through autowiring. Renaming modules, package paths, or group names can break worker startup without any static guard.
- Safe modification: Keep workflow/activity registration names stable and add integration coverage that boots the worker app and asserts both groups resolve.
- Test coverage: No tests exercise `python_backend_template/workflows/app.py` or `python_backend_template/workflows/__main__.py`.

## Scaling Limits

**API process scaling is not connected to the current runtime:**
- Current capacity: `python_backend_template/api/__main__.py` starts one Uvicorn `Server` in-process and does not use `workers` or `workers_timeout` from `python_backend_template/common/settings.py`.
- Limit: Throughput, fault isolation, and zero-downtime deployment options remain bounded to a single process implementation until a real process manager or orchestrator contract is added.
- Scaling path: Either remove the unused worker settings or switch the production runtime to a supervisor that consumes them intentionally.

**Temporal worker concurrency is local-only and hardcoded to one queue:**
- Current capacity: `python_backend_template/workflows/__main__.py` uses one `Worker` instance with task queue `"python_backend_template"` and a thread pool sized only by `temporal__max_workers`.
- Limit: Workload separation, multi-queue routing, and workload-specific scaling are not modeled yet.
- Scaling path: Externalize task queue naming and worker topology into configuration, then add separate worker processes per workload type when real workflows appear.

## Dependencies at Risk

**Unpinned infrastructure images and shell bootstrap steps reduce reproducibility:**
- Risk: `docker-compose.yml` uses `temporalio/auto-setup:latest` and `temporalio/ui:latest`, while `Dockerfile.dev` clones Oh My Zsh plugins directly from GitHub during image build.
- Impact: Local environments can change under the same commit, which makes debugging and onboarding less deterministic.
- Migration plan: Pin image tags and plugin commit SHAs, or remove non-essential shell customization from the dev image build.

## Missing Critical Features

**There is no integrated outbox processor yet:**
- Problem: The repository models outbox messages and exposes retry-related settings, but there is no polling loop, dispatcher, or worker that consumes `python_backend_template/components/service/outbox_service.py`.
- Blocks: Reliable message delivery, retry handling, and any workflow/event publication path that depends on the outbox pattern.

**Health reporting does not verify dependencies:**
- Problem: `/health` always returns `{"status": "ok"}` and does not check the database, Temporal, or other resources initialized during startup.
- Blocks: Meaningful readiness checks for deployments and fast diagnosis when downstream services are unavailable.

**Migration rollback support is intentionally absent:**
- Problem: The initial migration raises `NotImplementedError` in `downgrade()`.
- Blocks: Safe rollback during failed releases or schema experiments in shared environments.

## Test Coverage Gaps

**Runtime boot paths are not covered:**
- What's not tested: `python -m python_backend_template.boot.api`, `python -m python_backend_template.boot.workflows`, container startup paths, and `Container.init_resources()` / `shutdown_resources()` behavior.
- Files: `python_backend_template/boot/api/__main__.py`, `python_backend_template/boot/workflows/__main__.py`, `python_backend_template/common/app.py`, `Dockerfile`, `docker-compose.yml`
- Risk: Import-time regressions or resource initialization failures can land while unit tests remain green.
- Priority: High

**API routing, middleware, and DI wiring are not covered by integration tests:**
- What's not tested: FastAPI route registration, `Depends(Provide[...])` wiring, request-scoped DB session setup, and the `/user` endpoint transaction boundary.
- Files: `python_backend_template/api/routes/home.py`, `python_backend_template/api/routes/v1/user.py`, `python_backend_template/api/middlewares/db_session.py`, `python_backend_template/common/app.py`
- Risk: The current unit tests validate individual services and repositories, but not the HTTP stack that composes them.
- Priority: High

**Database and migration flows are only tested with mocks:**
- What's not tested: SQLAlchemy async sessions against a real PostgreSQL instance, Alembic upgrade behavior, unique constraint handling for `user.email`, and the missing outbox schema path.
- Files: `python_backend_template/components/repo/user_repo.py`, `python_backend_template/components/repo/outbox_repo.py`, `alembic/env.py`, `alembic/versions/31244f9326cf_create_users_table.py`
- Risk: Query behavior, transaction semantics, and migration drift can differ from the mocked unit-test expectations.
- Priority: High

---

*Concerns audit: 2026-04-20*
