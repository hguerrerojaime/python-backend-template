# Testing Patterns

**Analysis Date:** 2026-04-20

## Test Framework

**Runner:**
- `pytest` is the committed test runner in `pyproject.toml` under `[dependency-groups].dev`.
- Config: no `pytest.ini`, `tox.ini`, `conftest.py`, or `[tool.pytest.*]` section in `pyproject.toml` is committed. Test discovery currently relies on pytest defaults plus the `tests/` directory layout.

**Assertion Library:**
- Native pytest assertions are used throughout the suite. Examples are plain `assert` statements in `tests/unit/di/test_configure.py`, `tests/unit/components/service/test_user_service.py`, and `tests/unit/components/repo/test_outbox_repo.py`.
- `pytest.raises(...)` is used for exception assertions, as shown in `tests/unit/components/repo/test_outbox_repo.py`.

**Run Commands:**
```bash
make test           # Run tests inside the dev container
make docker-test    # Run `make test` through Docker from the host
uv run pytest       # Run pytest directly in the active uv environment
```

- `Makefile` guards `make test` behind `INSIDE_DEV_CONTAINER=true`, so host-side verification should use `make docker-test`.
- `README.md` documents `uv run pytest` as the direct local command.

## Test File Organization

**Location:**
- Tests live under the repository-root `tests/` package.
- The current suite is unit-only and mirrors application domains under `tests/unit/`, for example `tests/unit/di/`, `tests/unit/components/service/`, and `tests/unit/components/repo/`.

**Naming:**
- Test files follow `test_*.py`, for example `tests/unit/di/test_decorators.py`, `tests/unit/components/service/test_foo_service.py`, and `tests/unit/components/repo/test_user_repo.py`.
- Test functions also follow `test_*` and describe behavior rather than implementation, for example `test_register_user_delegates_to_repo()` and `test_group_registers_group_metadata()`.

**Structure:**
```text
tests/
└── unit/
    ├── components/
    │   ├── repo/
    │   │   ├── helpers.py
    │   │   ├── test_outbox_repo.py
    │   │   └── test_user_repo.py
    │   └── service/
    │       ├── test_foo_service.py
    │       ├── test_outbox_service.py
    │       └── test_user_service.py
    └── di/
        ├── test_configure.py
        └── test_decorators.py
```

## Test Structure

**Suite Organization:**
```python
def test_register_user_delegates_to_repo() -> None:
    repo = AsyncMock()
    cmd = RegisterUserCmd(email="user@example.com")
    expected = User.model_validate({...})
    repo.create_user.return_value = expected

    service = UserService(user_repo=repo)

    result = asyncio.run(service.register_user(cmd))

    assert result == expected
    repo.create_user.assert_awaited_once_with(cmd)
```

- The common pattern is arrange, invoke with `asyncio.run(...)`, then assert return values plus collaborator interactions.

**Patterns:**
- Setup pattern: build dependencies inline inside each test instead of relying on shared fixtures. Examples are `repo = AsyncMock()` in `tests/unit/components/service/test_outbox_service.py` and `session = session_mock()` in `tests/unit/components/repo/test_user_repo.py`.
- Teardown pattern: none established. Tests rely on local mocks and short-lived coroutine execution.
- Assertion pattern: assert both the returned domain object and the exact collaborator call, for example `assert_awaited_once_with(...)` in service tests and SQL/query assertions in `tests/unit/components/repo/test_outbox_repo.py`.

## Mocking

**Framework:** `unittest.mock` plus pytest helpers

**Patterns:**
```python
repo = AsyncMock()
service = UserService(user_repo=repo)

result = asyncio.run(service.register_user(cmd))

repo.create_user.assert_awaited_once_with(cmd)
```

```python
with patch("python_backend_template.components.repo.outbox_repo.now", return_value=now):
    result = run(repo.update_status(message_id, Status.PROCESSED, session=session))
```

- Use `AsyncMock` for async collaborators such as repositories and Temporal clients, as in `tests/unit/components/service/test_foo_service.py`, `tests/unit/components/service/test_user_service.py`, and `tests/unit/components/service/test_outbox_service.py`.
- Use `MagicMock` for SQLAlchemy session doubles and result objects in `tests/unit/components/repo/helpers.py`.
- Use `patch(...)` for time and UUID seams instead of introducing custom wrappers, as in `tests/unit/components/service/test_foo_service.py` and `tests/unit/components/repo/test_outbox_repo.py`.
- Use pytest’s `monkeypatch` for environment variable configuration tests, as in `tests/unit/di/test_configure.py`.

**What to Mock:**
- Mock repository collaborators when testing services, following `tests/unit/components/service/test_user_service.py` and `tests/unit/components/service/test_outbox_service.py`.
- Mock Temporal client calls when testing workflow-triggering services, following `tests/unit/components/service/test_foo_service.py`.
- Mock database sessions and SQLAlchemy result objects when testing repositories, following `tests/unit/components/repo/helpers.py`, `tests/unit/components/repo/test_user_repo.py`, and `tests/unit/components/repo/test_outbox_repo.py`.
- Patch module-local clock and ID generators when deterministic assertions matter.

**What NOT to Mock:**
- Do not mock the domain models being returned. Tests usually create real `RegisterUserCmd`, `User`, `SubmitOutboxMessageCmd`, and `OutboxMessage` instances from `python_backend_template/domain/user.py` and `python_backend_template/domain/outbox.py`.
- Do not replace repository or service classes with framework-specific test harnesses when a direct constructor and a mock dependency is enough. The existing suite stays at the Python object boundary rather than spinning up FastAPI, DI containers, or real database engines.

## Fixtures and Factories

**Test Data:**
```python
def _message(*, id: str = "...", status: Status = Status.PENDING) -> OutboxMessage:
    return OutboxMessage.model_validate({...})
```

```python
def session_mock() -> MagicMock:
    session = MagicMock()
    session.flush = AsyncMock()
    session.execute = AsyncMock()
    session.query = MagicMock()
    return session
```

- Shared lightweight helpers live in `tests/unit/components/repo/helpers.py`.
- Test-local factories are preferred when the shape is specific to one module, for example `_message()` in `tests/unit/components/service/test_outbox_service.py` and `_assign_submit_defaults()` in `tests/unit/components/repo/test_outbox_repo.py`.
- There is no global `conftest.py` fixture layer yet.

**Location:**
- Reusable repository-test helpers live beside the repo tests in `tests/unit/components/repo/helpers.py`.
- Service and DI tests currently keep data builders inside each test module instead of exporting shared fixtures.

## Coverage

**Requirements:** None enforced.

**View Coverage:**
```bash
Not configured
```

- No coverage dependency, `.coveragerc`, or `make coverage` target is committed.
- Verification currently means running pytest successfully rather than meeting a numeric threshold.

## Test Types

**Unit Tests:**
- Present and actively used for DI helpers, services, and repositories.
- Current unit targets are `python_backend_template/di/configure.py`, `python_backend_template/di/decorators.py`, `python_backend_template/components/service/*.py`, and `python_backend_template/components/repo/*.py`.

**Integration Tests:**
- Not present.
- No committed tests exercise `python_backend_template/api/__main__.py`, `python_backend_template/api/routes/`, `python_backend_template/common/app.py`, `python_backend_template/db/transaction.py`, or the FastAPI middleware in `python_backend_template/api/middlewares/db_session.py`.

**E2E Tests:**
- Not used.
- No HTTP black-box suite, Temporal worker integration suite, or database-backed end-to-end test harness is committed.

## Common Patterns

**Async Testing:**
```python
temporal = AsyncMock()
result = asyncio.run(service.say_hello(temporal=temporal))
temporal.execute_workflow.assert_awaited_once_with(...)
```

- The suite uses `asyncio.run(...)` directly rather than `pytest.mark.asyncio` or `pytest-asyncio`.
- Async assertions rely on `AsyncMock.assert_awaited_once_with(...)`.

**Error Testing:**
```python
with pytest.raises(ValueError, match=str(message_id)):
    run(repo.update_status(message_id, Status.FAILED, session=session))
```

- Error assertions check both exception type and message fragments where the identifier matters.

**Query/Boundary Verification:**
```python
executed_statement = session.execute.await_args.args[0]
compiled = str(executed_statement.compile(compile_kwargs={"literal_binds": True})).lower()
assert "where outbox.status = 'pending'" in compiled
assert executed_statement._for_update_arg.skip_locked is True
```

- Repository tests inspect SQLAlchemy statements directly instead of relying only on collaborator-call counts. `tests/unit/components/repo/test_outbox_repo.py` is the reference pattern for query-shape assertions.

## Verification Workflow

- Inside the dev container, use `make test` as the default repository verification command.
- From the host, use `make docker-test`; `Makefile` rejects `make test` unless `INSIDE_DEV_CONTAINER=true`.
- `uv run pytest` is still a valid direct command when working in an already-prepared Python environment, and it matches the command run by `make test`.
- No narrower pytest selection commands are documented in the repository yet, but the current suite layout supports standard pytest targeting such as `uv run pytest tests/unit/components/service/test_user_service.py`.

## Current Gaps

- No integration coverage exists for the FastAPI layer in `python_backend_template/api/routes/home.py`, `python_backend_template/api/routes/v1/user.py`, or the middleware in `python_backend_template/api/middlewares/db_session.py`.
- No tests cover app bootstrap and DI wiring in `python_backend_template/common/app.py`, `python_backend_template/api/app.py`, or `python_backend_template/workflows/app.py`.
- No tests cover transaction edge cases in `python_backend_template/db/transaction.py` or workflow modules in `python_backend_template/workflows/`.
- No shared fixture layer exists yet, so reuse currently depends on module-local helpers.

---

*Testing analysis: 2026-04-20*
