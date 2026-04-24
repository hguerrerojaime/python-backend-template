# Coding Conventions

**Analysis Date:** 2026-04-20

## Naming Patterns

**Files:**
- Use lowercase `snake_case.py` module names across the application and tests. Current examples include `python_backend_template/api/routes/v1/user.py`, `python_backend_template/components/service/outbox_service.py`, `python_backend_template/db/models/base.py`, and `tests/unit/components/repo/test_outbox_repo.py`.
- Reserve `__init__.py` for package markers, re-exports, and router assembly. Current examples are `python_backend_template/common/__init__.py`, `python_backend_template/api/routes/__init__.py`, `python_backend_template/api/routes/v1/__init__.py`, `python_backend_template/di/__init__.py`, and `python_backend_template/db/__init__.py`.
- Name test modules `test_*.py` and mirror the package shape being tested under `tests/unit/`, for example `tests/unit/components/service/test_user_service.py` for `python_backend_template/components/service/user_service.py`.

**Functions:**
- Use `snake_case` for functions and methods. Representative examples are `create_app()` in `python_backend_template/api/app.py`, `register_db_session_middleware()` in `python_backend_template/api/middlewares/db_session.py`, `register_user()` in `python_backend_template/components/service/user_service.py`, and `parse_bool()` in `python_backend_template/common/utils.py`.
- Prefix tests with `test_` and describe observable behavior in the name, for example `test_submit_message_adds_model_and_returns_domain_message()` in `tests/unit/components/repo/test_outbox_repo.py` and `test_configure_falls_back_to_default_for_optional_values()` in `tests/unit/di/test_configure.py`.
- Use leading underscores for private helpers that stay module-local, for example `_configure_logging()` in `python_backend_template/common/app.py`, `_model_to_domain()` in `python_backend_template/components/repo/outbox_repo.py`, `_calculate_backoff_jitter()` in `python_backend_template/components/service/outbox_service.py`, and `_message()` in `tests/unit/components/service/test_outbox_service.py`.

**Variables:**
- Use `snake_case` for locals, parameters, and attributes, including DI entrypoints such as `user_repo`, `outbox_repo`, `session_factory`, `next_attempt_at`, and `message_id` in `python_backend_template/components/service/user_service.py`, `python_backend_template/components/service/outbox_service.py`, `python_backend_template/api/middlewares/db_session.py`, and `tests/unit/components/repo/test_outbox_repo.py`.
- Use `UPPER_SNAKE_CASE` for settings constants and decorator metadata keys, for example `SETTINGS` in `python_backend_template/common/settings.py`, `REQUIRED` in `python_backend_template/di/configure.py`, `AUTOWIRED_CONTAINER_KEY` in `python_backend_template/di/autowire.py`, and `PROVIDER_TYPE_ATTR` in `python_backend_template/di/decorators.py`.
- Keep configuration keys lowercase and use double underscores to model nested provider config paths, for example `log__level`, `database__dsn`, `temporal__target`, and `outbox__max_attempts` in `python_backend_template/common/settings.py`.

**Types:**
- Use `PascalCase` for classes, Pydantic models, enums, and SQLAlchemy models, for example `UserService` in `python_backend_template/components/service/user_service.py`, `OutboxRepo` in `python_backend_template/components/repo/outbox_repo.py`, `RegisterUserCmd` in `python_backend_template/domain/user.py`, `Status` in `python_backend_template/domain/outbox.py`, and `UserModel` in `python_backend_template/db/models/user.py`.
- Prefer built-in generic syntax and union operators over legacy `typing` forms where the file already uses modern typing, for example `dict[str, str]` in `python_backend_template/api/routes/home.py`, `AsyncSession | None` in `python_backend_template/db/context.py`, and `list[OutboxMessage]` in `python_backend_template/components/repo/outbox_repo.py`.
- Existing older typing imports remain in some modules, so match the surrounding file instead of forcing a repo-wide rewrite. Examples include `Set` and `Optional` in `python_backend_template/common/app.py` and `python_backend_template/di/autowire.py`, and `List` in `python_backend_template/components/service/outbox_service.py`.

## Code Style

**Formatting:**
- Follow 4-space indentation with Black-compatible wrapping. Multi-line provider declarations in `python_backend_template/common/container.py`, SQLAlchemy statements in `python_backend_template/components/repo/outbox_repo.py`, and long assertions in `tests/unit/components/repo/test_outbox_repo.py` follow that style.
- Prefer double-quoted strings in production code and tests. This is the dominant style in `python_backend_template/common/app.py`, `python_backend_template/components/service/foo_service.py`, `python_backend_template/domain/outbox.py`, and `tests/unit/components/service/test_user_service.py`.
- Keep blank lines between import blocks and top-level declarations, and keep route handlers and service methods short unless orchestration requires more space.

**Linting:**
- No committed linter or formatter configuration is present. The repository does not include `ruff.toml`, `.ruff.toml`, `pyproject.toml` tool sections for Ruff or Black, `.editorconfig`, or pre-commit hooks.
- Treat the current source layout under `python_backend_template/` and `tests/` as the canonical style reference until tooling is configured.

## Import Organization

**Order:**
1. Standard library imports first. Examples: `asyncio`, `sys`, and `uuid4` in `python_backend_template/common/app.py`, `python_backend_template/api/__main__.py`, and `python_backend_template/components/service/foo_service.py`.
2. Third-party imports second. Examples: `from fastapi import APIRouter, Depends` in `python_backend_template/api/routes/v1/user.py`, `from dependency_injector.wiring import inject, Provide` in multiple API and service modules, and `from sqlalchemy.ext.asyncio import AsyncSession` in repository modules.
3. Local `python_backend_template` imports last. Examples: `from python_backend_template.components.service.user_service import UserService` in `python_backend_template/api/routes/v1/user.py` and `from python_backend_template.domain.outbox import OutboxMessage` in `python_backend_template/components/repo/outbox_repo.py`.

**Path Aliases:**
- No alias system is configured. Use package-qualified imports rooted at `python_backend_template`, as in `python_backend_template/api/__main__.py`, `python_backend_template/common/container.py`, and `tests/unit/components/service/test_foo_service.py`.
- Use package-relative imports only inside package `__init__.py` files if re-exporting is required. Most current package initializers use absolute imports instead, for example `python_backend_template/common/__init__.py`, `python_backend_template/di/__init__.py`, and `python_backend_template/db/__init__.py`.

## Error Handling

**Patterns:**
- Raise exceptions at the infrastructure boundary when required context is missing. `python_backend_template/db/transaction.py` raises `RuntimeError` when no active database session is present, and `python_backend_template/di/autowire.py` raises `ValueError` if the container is not a `dependency_injector` container.
- Raise `ValueError` for missing repository records and invalid conversions. Examples are `update_status()` and `schedule_retry()` in `python_backend_template/components/repo/outbox_repo.py` and `parse_bool()` in `python_backend_template/common/utils.py`.
- Keep route handlers thin and let lower layers propagate failures. `python_backend_template/api/routes/home.py` and `python_backend_template/api/routes/v1/user.py` do not catch exceptions locally.
- Handle shutdown noise explicitly where interruption is expected. `python_backend_template/common/app.py` suppresses `asyncio.CancelledError`, and `python_backend_template/api/__main__.py` plus `python_backend_template/workflows/__main__.py` swallow `KeyboardInterrupt`.

## Logging

**Framework:** Mixed `loguru` and standard-library `logging`

**Patterns:**
- Use `loguru.logger` for application lifecycle and workflow/service events. Current examples are `_configure_logging()` and container startup/shutdown logs in `python_backend_template/common/app.py` plus the workflow result log in `python_backend_template/components/service/foo_service.py`.
- Use `logging.getLogger(__name__)` in the DI autowiring subsystem. `python_backend_template/di/autowire.py` logs component scanning, registration, and wiring through a module logger.
- Format log messages with `%s` placeholders even when using `loguru`. Existing examples are `logger.info("Received result from workflow: %s", result)` in `python_backend_template/components/service/foo_service.py` and the DI scan logs in `python_backend_template/di/autowire.py`.
- Logging is not pervasive. Repository modules, most services, and route handlers do not log on the happy path, so new logging should stay targeted to lifecycle, orchestration, and failure edges.

## Comments

**When to Comment:**
- Prefer docstrings on public classes, app factories, decorators, and persistence helpers. Representative examples are in `python_backend_template/common/app.py`, `python_backend_template/common/container.py`, `python_backend_template/db/transaction.py`, `python_backend_template/db/models/base.py`, and `python_backend_template/components/repo/outbox_repo.py`.
- Use inline comments sparingly for intent that is not obvious from the code. Current examples include the Ctrl+C teardown note in `python_backend_template/common/app.py`, the settings guidance in `python_backend_template/common/settings.py`, and the flush comments in `python_backend_template/components/repo/user_repo.py` and `python_backend_template/components/repo/outbox_repo.py`.

**JSDoc/TSDoc:**
- Not applicable. This repository is Python-only under `python_backend_template/` and `tests/`.
- Use Python docstrings rather than block comments when documenting callables or classes.

## Function Design

**Size:**
- Keep API handlers and simple service methods thin. `health()` and `foo()` in `python_backend_template/api/routes/home.py`, `create_user()` in `python_backend_template/api/routes/v1/user.py`, and `register_user()` in `python_backend_template/components/service/user_service.py` delegate immediately to lower layers.
- Concentrate orchestration in bootstrap, repository, and workflow modules. Examples include `create_app()` in `python_backend_template/common/app.py`, `main()` in `python_backend_template/api/__main__.py` and `python_backend_template/workflows/__main__.py`, and `poll_messages()` in `python_backend_template/components/repo/outbox_repo.py`.

**Parameters:**
- Annotate parameters explicitly, including injected dependencies and request payloads. Examples: `foo_service: FooService = Depends(Provide["aw.foo_service"])` in `python_backend_template/api/routes/home.py`, `user_repo: UserRepo = Provide["aw.user_repo"]` in `python_backend_template/components/service/user_service.py`, and `session: AsyncSession` in repository methods.
- Use DI defaults directly in signatures for injected configuration and providers, for example `temporal: Temporal = Provide[Container.temporal]` in `python_backend_template/components/service/foo_service.py` and `max_attempts: int = Provide["config.outbox__max_attempts.as_int"]` in `python_backend_template/components/service/outbox_service.py`.

**Return Values:**
- Annotate return types consistently, including async return models and context managers. Examples include `async def create_user(...) -> User` in `python_backend_template/api/routes/v1/user.py`, `def get_session() -> AsyncSession | None` in `python_backend_template/db/context.py`, and `async def create_app() -> AsyncGenerator[Container, None]` in `python_backend_template/api/app.py`.
- Return domain models from service and repository layers rather than raw ORM objects. `python_backend_template/components/repo/user_repo.py` and `python_backend_template/components/repo/outbox_repo.py` both map SQLAlchemy models to Pydantic models before returning.

## Module Design

**Exports:**
- Use package `__init__.py` modules as small barrels that define the public surface with `__all__`. Current examples are `python_backend_template/common/__init__.py`, `python_backend_template/api/routes/__init__.py`, `python_backend_template/api/middlewares/__init__.py`, `python_backend_template/di/__init__.py`, and `python_backend_template/db/__init__.py`.
- Keep module responsibilities narrow:
  - HTTP routing in `python_backend_template/api/routes/home.py` and `python_backend_template/api/routes/v1/user.py`
  - app bootstrap in `python_backend_template/api/app.py`, `python_backend_template/common/app.py`, and `python_backend_template/workflows/app.py`
  - DI setup in `python_backend_template/di/configure.py`, `python_backend_template/di/decorators.py`, and `python_backend_template/di/autowire.py`
  - persistence in `python_backend_template/components/repo/`
  - business logic in `python_backend_template/components/service/`
  - domain contracts in `python_backend_template/domain/`

**Barrel Files:**
- Barrel files are used consistently through package `__init__.py` modules instead of separate aggregator files. Follow the existing pattern rather than introducing ad hoc module registries.

## Working Rules For New Code

- Put new route handlers under `python_backend_template/api/routes/` or `python_backend_template/api/routes/v1/`, keep them thin, and inject services with `Depends(Provide[...])` as in `python_backend_template/api/routes/home.py` and `python_backend_template/api/routes/v1/user.py`.
- Put DI-managed services and repositories under `python_backend_template/components/` and decorate classes with `@singleton()` unless a different provider lifetime is required, matching `python_backend_template/components/service/user_service.py` and `python_backend_template/components/repo/outbox_repo.py`.
- Return domain models defined in `python_backend_template/domain/` from service and repository boundaries; keep SQLAlchemy models inside `python_backend_template/db/models/` and repository modules.
- Use package-qualified imports, explicit typing, and docstrings/comments only where they clarify intent beyond the code.
- Match the repository’s container-aware workflow: `make test` is the in-container verification path, `make docker-test` is the host wrapper, and `uv run pytest` is the direct local command documented in `README.md`.

---

*Convention analysis: 2026-04-20*
